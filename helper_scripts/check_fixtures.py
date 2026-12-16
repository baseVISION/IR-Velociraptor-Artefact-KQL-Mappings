#!/usr/bin/env python3
"""
Offline check of mappings/*.kql against tests/fixtures/*.jsonl (no ADX needed).

Reports:
  - fixture rows whose Artifact no routing function selects
  - mapped columns read from RawData whose key is missing/empty in the fixture row
    (unless listed in "_allow_empty")
  - KQL reserved words used as column names or bare RawData accessors
  - update policies with "IsTransactional": true
    (a failing transactional policy rolls back the whole RawVelociraptorEvents ingestion)

Releases are deployed into a fresh database (no migration path), so column order and types are free.
Helper columns whose name ends in "_" (intermediate extends, not projected) are not checked.

Usage: python3 helper_scripts/check_fixtures.py [--only REGEX]   (regex on the file name)
Exit code 0 = clean, 1 = findings.
"""
import argparse
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_mappings import load_known_issues, routes_in_body, split_known, split_statements  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESERVED = {"title", "type", "kind", "set", "by", "on", "in", "has", "contains", "where", "let",
            "project", "count", "range", "limit", "order", "sort", "top", "print", "as", "of",
            "with", "to", "and", "or", "not", "between", "flags", "extend", "summarize", "join", "union",
            "take", "distinct", "evaluate", "parse", "render", "search", "find", "filter", "database",
            "cluster", "table", "from", "asc", "desc", "hint", "step", "typeof", "int", "long", "string",
            "real", "bool", "datetime", "timespan", "dynamic", "guid", "decimal", "double"}
ASSIGN = re.compile(r"(?<![=!<>\w.\"'])(\w+)\s*=(?!=|~)")
RAWKEY = re.compile(r"RawData(?:\.(\w+)|\.?\[\s*[\"']([^\"']+)[\"']\s*\])")
# full accessor chain: RawData.a.b, RawData["a"]["b"], RawData.["a"].b (array indexes end the chain)
RAWPATH = re.compile(r"RawData((?:\.\w+|\.?\[\s*[\"'][^\"']+[\"']\s*\])+)")
PATHPART = re.compile(r"\.?\[\s*[\"']([^\"']+)[\"']\s*\]|\.(\w+)")


def lookup(row, path):
    """Value at a key path; None when a step is missing. A list stops the walk (value present)."""
    cur = row
    for k in path:
        if isinstance(cur, list):
            return cur
        if not isinstance(cur, dict):
            return None
        cur = cur.get(k)
    return cur


def parse_mapping(text):
    """-> (functions {name: body}, policies [(table, function, transactional)], tables {name: [cols]})"""
    functions, policies, tables = {}, [], {}
    for st in split_statements(text):
        m = re.match(r"\.create-or-alter function\s+(?:with\s*\([^)]*\)\s*)?(\w+)\s*\([^)]*\)\s*\{(.*)\}\s*$",
                     st, re.S)
        if m:
            functions[m.group(1)] = m.group(2)
            continue
        m = re.match(r"\.alter(?:-merge)? table\s+(\w+)\s+policy update\s+@'(.*)'\s*$", st, re.S)
        if m:
            for p in json.loads(m.group(2)):
                fn = p.get("Query", "").split("(")[0].strip()
                policies.append((m.group(1), fn, bool(p.get("IsTransactional"))))
            continue
        m = re.match(r"\.create(?:-merge)? table\s+(\w+)\s*\((.*)\)\s*$", st, re.S)
        if m:
            tables[m.group(1)] = re.findall(r"\[?'?(\w+)'?\]?\s*:\s*\w+", m.group(2))
    return functions, policies, tables


def column_refs(body):
    """[(column, {raw top-level keys})] for every assignment that reads RawData."""
    out = []
    marks = list(ASSIGN.finditer(body))
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(body)
        seg = body[m.end():end]
        paths = {tuple(a or b for a, b in PATHPART.findall(chain)) for chain in RAWPATH.findall(seg)}
        if paths:
            out.append((m.group(1), paths))
    return out


def check(mapping_dir, fixture_dir, only, known=None):
    """known: parsed tests/known_issues.json (columns listed there are not reported)."""
    errors = []
    routes = {}      # artifact -> [(file, column refs)]
    for path in sorted(glob.glob(os.path.join(mapping_dir, "*.kql"))):
        name = os.path.basename(path)
        text = open(path, encoding="utf-8").read()
        functions, policies, tables = parse_mapping(text)
        selected = not only or re.search(only, name)
        for table, fn, tx in policies:
            body = functions.get(fn)
            if body is None:
                continue
            for a in routes_in_body(body):
                routes.setdefault(a, []).append((name, column_refs(body)))
            if selected and tx:
                errors.append(f"{name}: {table} update policy has \"IsTransactional\": true (use false)")
        if not selected:
            continue
        for table, cols in tables.items():
            for c in cols:
                if c in RESERVED:
                    errors.append(f"{name}: {table} column '{c}' is a KQL reserved word")
        for fn, body in functions.items():
            for key in re.findall(r"RawData\.(\w+)", body):
                if key in RESERVED:
                    errors.append(f"{name}: {fn} uses bare RawData.{key} (reserved word, use RawData[\"{key}\"])")
    for path in sorted(glob.glob(os.path.join(fixture_dir, "*.jsonl"))):
        fname = os.path.basename(path)
        if only and not re.search(only, fname):
            continue
        for n, line in enumerate(open(path, encoding="utf-8"), 1):
            if not line.strip():
                continue
            where = f"{fname}:{n}"
            try:
                d = json.loads(line)
            except json.JSONDecodeError as e:
                errors.append(f"{where}: invalid JSON ({e})")
                continue
            artifact, row, allow = d.get("_artifact"), d.get("row") or {}, set(d.get("_allow_empty", []))
            hits = list(routes.get(artifact, []))
            for key, val in routes.items():
                if key.endswith("*") and artifact and artifact.startswith(key[:-1]):
                    hits += val
            if not hits:
                errors.append(f"{where}: no mapping routes {artifact}")
                continue
            for mfile, refs in hits:
                for col, keys in refs:
                    # Timestamp always falls back to the collection time; checked in the lab test
                    if col in allow or col == "Timestamp" or col.endswith("_"):
                        continue
                    if known and not split_known([artifact], [col], known)[0]:
                        continue
                    if not any(lookup(row, p) not in (None, "") for p in keys):
                        shown = " or ".join(".".join(p) for p in sorted(keys))
                        errors.append(f"{where}: {artifact} ({mfile}) column {col} reads "
                                      f"{shown}, missing in row and not in _allow_empty")
    return errors


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--only", help="regex on mapping and fixture file names")
    args = p.parse_args()
    errors = check(os.path.join(REPO, "mappings"), os.path.join(REPO, "tests", "fixtures"), args.only,
                   load_known_issues())
    for e in errors:
        print(e)
    print(f"{len(errors)} finding(s)")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
