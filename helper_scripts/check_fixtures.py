#!/usr/bin/env python3
"""
Offline check of mappings/*.kql against tests/fixtures/*.jsonl (no ADX needed).

Reports:
  - fixture rows whose Artifact no routing function selects
  - mapped columns read from RawData whose key is missing/empty in the fixture row
    (unless listed in "_allow_empty")
  - KQL reserved words used as column names or bare RawData accessors
  - update policies with "IsTransactional": true on tables that are not legacy
    (a failing transactional policy rolls back the whole RawVelociraptorEvents ingestion)
  - columns that look like secrets (passwords, private keys, hashes of credentials)

Usage: python3 helper_scripts/check_fixtures.py [--only REGEX]   (regex on the file name)
Exit code 0 = clean, 1 = findings.
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_mappings import load_known_issues, routes_in_body, split_known, split_statements  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Last shipped state before the full-coverage round; its transactional tables are legacy (production).
LEGACY_BASELINE = "ea27e23~1"
RESERVED = {"title", "type", "kind", "set", "by", "on", "in", "has", "contains", "where", "let",
            "project", "count", "range", "limit", "order", "sort", "top", "print", "as", "of",
            "with", "to", "and", "or", "not", "between", "flags", "extend", "summarize", "join", "union",
            "take", "distinct", "evaluate", "parse", "render", "search", "find", "filter", "database",
            "cluster", "table", "from", "asc", "desc", "hint", "step", "typeof", "int", "long", "string",
            "real", "bool", "datetime", "timespan", "dynamic", "guid", "decimal", "double"}
SECRET = re.compile(r"(?i:password|passwd|privatekey|recoverykey|secretkey|apikey)"
                    r"|(?:^|[a-z_])(?:NT|Nt|LM|Lm)(?:pwd)?Hash")   # NTHash/LmpwdHash, not DocumentHash
SECRET_OK = re.compile(r"(?i)(lastset|last_set|age$|required|expire|changed|count|length|policy|"
                       r"hint|neverexpires|set$|present|exists|type$|file|path|date|days|properties)")
# Existing production tables with secret-like columns (decision pending, see plan Task 5).
SECRET_ALLOW_FILES = {"Windows.Forensics.SAM.kql"}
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


# Last published state (pushed and delivered as ADX update package); its column order is fixed.
SHIPPED_BASELINE = "bbbe48c"


def shipped_tables():
    try:
        text = subprocess.run(["git", "-C", REPO, "show", f"{SHIPPED_BASELINE}:all_mappings.kql"],
                              capture_output=True, text=True, check=True).stdout
    except (subprocess.CalledProcessError, FileNotFoundError):
        return {}
    return parse_mapping(text)[2]


def legacy_transactional():
    try:
        text = subprocess.run(["git", "-C", REPO, "show", f"{LEGACY_BASELINE}:all_mappings.kql"],
                              capture_output=True, text=True, check=True).stdout
    except (subprocess.CalledProcessError, FileNotFoundError):
        return set()
    return {t for t, _, tx in parse_mapping(text)[1] if tx}


def check(mapping_dir, fixture_dir, only, legacy_tables=frozenset(), known=None, shipped=None):
    """known: parsed tests/known_issues.json (columns listed there are not reported).
    shipped: {table: [columns]} of a published state; new columns may only be appended."""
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
            if selected and tx and table not in legacy_tables:
                errors.append(f"{name}: {table} update policy has \"IsTransactional\": true "
                              f"(use false for new tables)")
        if not selected:
            continue
        for table, cols in tables.items():
            old = (shipped or {}).get(table)
            if old and cols[:len(old)] != old:
                errors.append(f"{name}: {table} changes the column order of the published table "
                              f"(new columns only at the end; published: {', '.join(old)})")
            elif old and len(cols) > len(old) and not re.search(rf"^\.create-merge table\s+{table}\b", text, re.M):
                errors.append(f"{name}: {table} adds columns to a published table: use .create-merge table "
                              f"(.create table is a no-op on an existing table)")
            for c in cols:
                if c in RESERVED:
                    errors.append(f"{name}: {table} column '{c}' is a KQL reserved word")
                if SECRET.search(c) and not SECRET_OK.search(c) and name not in SECRET_ALLOW_FILES:
                    errors.append(f"{name}: {table} column '{c}' looks like a secret (keep it in RawData)")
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
                    if col in allow or col == "Timestamp":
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
                   legacy_transactional(), load_known_issues(), shipped_tables())
    for e in errors:
        print(e)
    print(f"{len(errors)} finding(s)")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
