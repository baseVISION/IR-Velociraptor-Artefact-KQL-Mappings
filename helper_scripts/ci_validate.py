#!/usr/bin/env python3
"""
Mark mapped artifact sources as validated from a real collection of the artifact-tests workflow.

A source counts as validated when the CI run collected rows for it and every RawData key a mapping reads
exists in the real output schema (schema.json of the run). Only top-level keys are compared (schema.json has
no nested keys), and a column reading coalesce(A, B) passes when one of them exists. Each entry carries a
fingerprint of what the mappings read; when a mapping changes, its old evidence is dropped. A mapped key that the real output does not have
is drift: the source is not validated, an earlier validation of it is removed, and the drift is printed.
Sources without rows in this run keep their earlier evidence.

Input: one --report-dir per runner (the downloaded artifact-test-<os> folder with report.json and schema.json).
Output: coverage/validated_ci.json  {source: {"os", "run", "date", "velociraptor", "rows"}}

Usage:
  python3 helper_scripts/ci_validate.py --report-dir out/linux --os linux --run 123 --velociraptor v0.77.4 \\
      [--report-dir out/windows --os windows] [--date YYYY-MM-DD] [--out coverage/validated_ci.json]
Exit code 0 (drift is reported, it is not an error of this script).
"""
import argparse
import datetime
import glob
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_fixtures import column_refs, parse_mapping  # noqa: E402
from test_mappings import load_known_issues, routes_in_body  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(REPO, "coverage", "validated_ci.json")
OPTIONAL = os.path.join(REPO, "coverage", "optional_fields.tsv")
IGNORE_FILES = {"Windows.Registry.Hunter.kql"}  # maintainer's work in progress, not published


def mapping_routes(mapping_dir):
    """{artifact or "prefix*": [(mapping file, [(column, {key paths})])]}"""
    routes = {}
    for path in sorted(glob.glob(os.path.join(mapping_dir, "*.kql"))):
        name = os.path.basename(path)
        if name in IGNORE_FILES:
            continue
        functions, policies, _ = parse_mapping(open(path, encoding="utf-8").read())
        for _, fn, _ in policies:
            body = functions.get(fn)
            if body is None:
                continue
            for a in routes_in_body(body):
                routes.setdefault(a, []).append((name, column_refs(body)))
    return routes


def hits_for(source, routes):
    hits = list(routes.get(source, []))
    for key, val in routes.items():
        if key.endswith("*") and source.startswith(key[:-1]):
            hits += val
    return hits


def fingerprint(hits):
    """Short hash of what the mappings read for one source: evidence is only valid for this state of the mapping."""
    refs = sorted((mfile, col, sorted(".".join(p) for p in paths)) for mfile, rs in hits for col, paths in rs)
    return hashlib.sha256(json.dumps(refs).encode()).hexdigest()[:12]


def fingerprints(mapping_dir, sources):
    """{source: fingerprint} for the sources the current mappings route (others are left out)."""
    routes = mapping_routes(mapping_dir)
    out = {}
    for s in sources:
        hits = hits_for(s, routes)
        if hits:
            out[s] = fingerprint(hits)
    return out


def load_optional(path=OPTIONAL):
    """{source: {output key, ...}} from coverage/optional_fields.tsv (source, keys, reason): top-level keys of the
    artifact output that are present only with some parameters or data; "*" = the whole schema depends on
    parameters (the source is not validated by CI)."""
    out = {}
    if not os.path.exists(path):
        return out
    for n, line in enumerate(open(path, encoding="utf-8")):
        parts = line.rstrip("\n").split("\t")
        if n == 0 or len(parts) < 2 or not parts[0].strip() or line.startswith("#"):
            continue
        out.setdefault(parts[0].strip(), set()).update(c.strip() for c in parts[1].split(",") if c.strip())
    return out


def validate(mapping_dir, schema, rows, info, known=None, optional=None):
    """-> (validated {source: info + rows}, drift [message]). schema: {source: {"columns": {...}}}, rows: {source: n}
    optional: {source: {column or "*"}} columns a source legitimately does not have (load_optional)."""
    known = known or {}
    optional = optional or {}
    routes = mapping_routes(mapping_dir)
    validated, drift = {}, []
    for source in sorted(schema):
        if rows.get(source, 0) <= 0:
            continue
        hits = hits_for(source, routes)
        if not hits:
            continue
        columns = set(schema[source].get("columns", {}))
        artifact = source.split("/")[0]
        opt = optional.get(source, set()) | optional.get(artifact, set())
        if "*" in opt:
            continue
        known_cols = dict(known.get(artifact, {}), **known.get(source, {}))
        missing = []
        for mfile, refs in hits:
            for col, paths in refs:
                # every key is checked, also those read only by Timestamp or "_" helper columns
                if not paths or col in known_cols:
                    continue
                # output keys the artifact emits only with some parameters or data (optional_fields.tsv)
                if paths and all(p and p[0] in opt for p in paths):
                    continue
                if not any(p and p[0] in columns for p in paths):
                    shown = " or ".join(".".join(p) for p in sorted(paths))
                    missing.append(f"{source} ({mfile}): column {col} reads {shown}, not in the real output")
        if missing:
            drift += missing
        else:
            validated[source] = dict(info, rows=rows[source], mapping=fingerprint(hits))
    return validated, drift


SAME = ("os", "velociraptor", "mapping")


def merge(old, new, drifted, current):
    """Earlier evidence stays unless the source drifted or its mapping changed since (current: {source: fingerprint}
    of the mappings now, None = do not check). A new entry replaces an old one only when OS, Velociraptor version or
    mapping differ, so a repeated run with the same result changes nothing."""
    merged = {k: v for k, v in old.items() if k not in drifted
              and (current is None or (k in current and v.get("mapping") == current[k]))}
    for k, v in new.items():
        if k in merged and all(merged[k].get(f) == v.get(f) for f in SAME):
            continue
        merged[k] = v
    return dict(sorted(merged.items()))


def read_report_dir(path):
    report = json.load(open(os.path.join(path, "report.json"), encoding="utf-8"))
    schema = json.load(open(os.path.join(path, "schema.json"), encoding="utf-8"))
    rows = {}
    for a in report.get("artifacts", []):
        if a.get("status") != "ok":
            continue
        for src, v in a.get("sources", {}).items():
            rows[src] = max(rows.get(src, 0), int(v.get("rows", 0)))
    return schema, rows


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--report-dir", action="append", required=True, help="artifact-test-<os> folder (repeatable)")
    p.add_argument("--os", action="append", required=True, help="runner OS of each --report-dir, same order")
    p.add_argument("--run", required=True, help="workflow run id")
    p.add_argument("--velociraptor", default="", help="Velociraptor version of the run")
    p.add_argument("--date", default=datetime.date.today().isoformat())
    p.add_argument("--mappings", default=os.path.join(REPO, "mappings"))
    p.add_argument("--known", default=None, help="known issues file (default: tests/known_issues.json if present)")
    p.add_argument("--optional", default=OPTIONAL, help="optional fields file (coverage/optional_fields.tsv)")
    p.add_argument("--out", default=OUT)
    args = p.parse_args()
    if len(args.os) != len(args.report_dir):
        p.error("give one --os per --report-dir")
    known = load_known_issues() if args.known is None else (
        {} if not os.path.exists(args.known) else
        {i["artifact"]: {c: i for c in i.get("columns", [])} for i in json.load(open(args.known)).get("issues", [])})
    new, drift = {}, []
    for d, osname in zip(args.report_dir, args.os):
        schema, rows = read_report_dir(d)
        info = {"os": osname, "run": str(args.run), "date": args.date, "velociraptor": args.velociraptor}
        ok, dr = validate(args.mappings, schema, rows, info, known, load_optional(args.optional))
        new.update(ok)
        drift += dr
    drifted = {m.split(" (")[0] for m in drift}
    old = json.load(open(args.out, encoding="utf-8")) if os.path.exists(args.out) else {}
    current = fingerprints(args.mappings, set(old) | set(new))
    merged = merge(old, {k: v for k, v in new.items() if k not in drifted}, drifted, current)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(merged, f, indent=1, sort_keys=True)
        f.write("\n")
    added = sorted(set(merged) - set(old))
    removed = sorted(set(old) - set(merged))
    print(f"validated sources: {len(merged)} (+{len(added)} new, -{len(removed)} removed by drift or mapping change)")
    for m in drift:
        print("DRIFT", m)
    return 0


if __name__ == "__main__":
    sys.exit(main())
