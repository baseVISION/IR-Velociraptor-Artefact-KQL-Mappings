#!/usr/bin/env python3
"""
Run Velociraptor artifacts on a (seeded, throw-away) test machine and check their output.

Meant for the GitHub runner (.github/workflows/artifact-tests.yml) or a local VM/container.
Needs no ADX and no credentials: it only runs `velociraptor artifacts collect` locally.

Commands:
  fetch    Download the artifact packs of tests/artifact_tests/sources.json (Exchange,
           SQLiteHunter, Triage, Registry Hunter, Sigma, DetectRaptor, BaseVISION) into one
           definitions folder (velociraptor --definitions takes a single folder).
  collect  Collect every artifact of tests/artifact_tests/<os>.json as a real collection
           (zip with results, uploads metadata and log), one zip per artifact, then write
             <out>/report.md      human readable result
             <out>/report.json    machine readable result
             <out>/schema.json    output columns per artifact/source (for the next baseline)
             <out>/fixtures/      one row per source in the tests/fixtures format
           and compare with the baseline schema (tests/artifact_tests/schema_<os>.json).

Checks (exit code 1 if any fails):
  - artifact could not be collected (error, timeout, unknown artifact)
  - an expected seed trace was not found (missing detection = broken artifact or rule change)
  - a column of the baseline schema disappeared (renamed/removed output field)
Reported as warnings:
  - columns that are null in every row although the source returned rows
  - new columns, ERROR lines in the collection log, runtime > 3x baseline

Examples:
  python3 helper_scripts/artifact_test.py fetch --out /tmp/defs
  sudo python3 helper_scripts/artifact_test.py collect --os linux --velociraptor ./velociraptor \
       --definitions /tmp/defs --out /tmp/out
"""
import argparse
import concurrent.futures
import io
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.parse
import urllib.request
import zipfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TESTS = os.path.join(REPO, "tests", "artifact_tests")


# ---------------------------------------------------------------- fetch

def cmd_fetch(args):
    sources = json.load(open(os.path.join(TESTS, "sources.json")))["packs"]
    os.makedirs(args.out, exist_ok=True)
    total = 0
    for pack in sources:
        req = urllib.request.Request(pack["url"], headers={"User-Agent": "artifact-test"})
        try:
            data = urllib.request.urlopen(req, timeout=300).read()
        except Exception as e:  # a missing pack must not stop the others
            print(f"  FAIL {pack['name']}: {e}")
            continue
        n = 0
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            for name in z.namelist():
                if not name.lower().endswith((".yaml", ".yml")) or name.endswith("/"):
                    continue
                prefix = pack.get("path_prefix")
                if prefix and not name.startswith(prefix):
                    continue
                body = z.read(name)
                if not re.search(rb"^name:\s*\S", body, re.M):
                    continue  # not an artifact definition
                target = os.path.join(args.out, pack["name"].replace(" ", "_") + "__" +
                                      re.sub(r"[^A-Za-z0-9_.-]", "_", name))
                open(target, "wb").write(body)
                n += 1
        total += n
        print(f"  {pack['name']}: {n} artifact files")
    print(f"fetch: {total} artifact files in {args.out}")
    return total > 0


# ---------------------------------------------------------------- collect

# progress messages that name a file: "error" in them is part of the path (gpg-error.exe, error.log,
# "Windows Error Reporting"), not an error of the collection
PROGRESS = re.compile(r"^(Collecting|Checking|Uploading|Uploaded|Scanning|Reading|Opening) file\b", re.I)
NOISE = re.compile(r"permission denied|no such file|not found while", re.I)


def is_error_line(log):
    """True for a collection log entry that reports an error (level ERROR, or "error"/"panic" in the message)."""
    msg = log.get("message", "")
    if log.get("level") == "ERROR":
        return True
    if PROGRESS.search(msg.strip()) or NOISE.search(msg):
        return False
    return bool(re.search(r"\b(error|panic)\b", msg, re.I))


def read_zip(path):
    """{source: [rows]}, [log messages], {upload count} of a collection zip."""
    results, logs = {}, []
    with zipfile.ZipFile(path) as z:
        for name in z.namelist():
            if name.startswith("results/") and name.endswith(".json"):
                source = urllib.parse.unquote(name[len("results/"):-len(".json")])
                rows = []
                for line in z.read(name).decode("utf-8", "replace").splitlines():
                    if line.strip():
                        try:
                            rows.append(json.loads(line))
                        except ValueError:
                            pass
                results[source] = rows
            elif name == "log.json":
                for line in z.read(name).decode("utf-8", "replace").splitlines():
                    try:
                        logs.append(json.loads(line))
                    except ValueError:
                        pass
    return results, logs


def type_name(v):
    return {dict: "object", list: "array", bool: "bool", int: "number",
            float: "number", str: "string", type(None): "null"}[type(v)]


def schema_of(rows):
    """{column: type} - type of the first non-null value, 'null' if always null."""
    cols = {}
    for r in rows:
        for k, v in r.items():
            if cols.get(k, "null") == "null":
                cols[k] = type_name(v)
    return cols


def is_empty(v):
    return v is None or v == "" or v == [] or v == {}


def collect_one(spec, args):
    name = spec["name"]
    zip_path = os.path.join(args.out, "zips", re.sub(r"[^A-Za-z0-9_.-]", "_", name) + ".zip")
    cmd = [args.velociraptor, "--definitions", args.definitions, "--nobanner",
           "artifacts", "collect", name, "--output", zip_path]
    for k, v in spec.get("args", {}).items():
        # {{seed:key}} = value the seed script wrote into its manifest (e.g. a hash known only at runtime)
        v = re.sub(r"\{\{seed:([A-Za-z0-9_]+)\}\}", lambda m: str(args.seed_values.get(m.group(1), "")), str(v))
        cmd += ["--args", f"{k}={v}"]
    start = time.time()
    res = {"artifact": name, "status": "ok", "duration": 0, "sources": {}, "errors": []}
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=spec.get("timeout", args.timeout))
        res["duration"] = round(time.time() - start, 1)
        if not os.path.exists(zip_path):
            res["status"] = "failed"
            res["errors"] += (p.stderr or p.stdout or "").strip().splitlines()[-3:] or ["no output zip"]
            return res
    except subprocess.TimeoutExpired:
        res.update(status="timeout", duration=round(time.time() - start, 1))
        if not os.path.exists(zip_path):
            return res
    try:
        results, logs = read_zip(zip_path)
    except (zipfile.BadZipFile, OSError) as e:  # killed by the timeout while writing the zip
        res["errors"].append(f"unreadable zip: {e}")
        if res["status"] == "ok":
            res["status"] = "broken-zip"
        return res
    res["errors"] += [l.get("message", "").strip() for l in logs if is_error_line(l)]
    for source, rows in results.items():
        sch = schema_of(rows)
        always_empty = sorted(c for c in sch if rows and all(is_empty(r.get(c)) for r in rows))
        res["sources"][source] = {"rows": len(rows), "schema": sch, "always_empty": always_empty}
        res.setdefault("_rows", {})[source] = rows
    return res


def load_seed_manifest(path):
    """Seed manifest {"values": {...}, "steps": [{name, ok, error}]} written by the seed script, {} if none."""
    if not path or not os.path.exists(path):
        return {}
    raw = open(path, "rb").read()
    for enc in ("utf-8-sig", "utf-16"):
        try:
            return json.loads(raw.decode(enc))
        except (UnicodeDecodeError, ValueError):
            continue
    return {}


def environment_features():
    """What the test machine offers; expectations with an unmet "requires" are not checked
    (e.g. a container without systemd/docker - the GitHub runner has both)."""
    feats = set()
    if os.path.isdir("/run/systemd/system"):
        feats.add("systemd")
    if shutil.which("docker"):
        feats.add("docker")
    if os.name == "nt":
        feats.add("windows")
    return feats


FEATURES = environment_features()


def load_known_artifacts():
    """Artifact / source names listed in tests/known_issues.json (local file, not in git)."""
    p = os.path.join(os.path.dirname(TESTS), "known_issues.json")
    if not os.path.exists(p):
        return set()
    return {i["artifact"] for i in json.load(open(p)).get("issues", [])}


def check_expectations(spec, res):
    """[(source, marker, found)] for the seed traces this artifact must find."""
    out = []
    rows = res.get("_rows", {})
    for exp in spec.get("expect", []):
        if not set(exp.get("requires", [])) <= FEATURES:
            continue
        marker = exp["contains"]
        if "source" in exp:
            src, candidates = exp["source"], rows.get(exp["source"], [])
        else:  # any source of the artifact
            src = spec["name"]
            candidates = [r for k, v in rows.items() if k.split("/")[0] == spec["name"] for r in v]
        found = any(marker.lower() in json.dumps(r).lower() for r in candidates)
        out.append((src, marker, found, bool(exp.get("soft"))))
    return out


def fixture_rows(spec, res):
    """One row per source: preferably one that contains an expected marker."""
    markers = [e["contains"].lower() for e in spec.get("expect", [])] + ["vrtest"]
    out = []
    for source, rows in res.get("_rows", {}).items():
        if not rows:
            continue
        pick = next((r for r in rows if any(m in json.dumps(r).lower() for m in markers)), rows[0])
        out.append({"_artifact": source, "row": pick})
    return out


def cmd_collect(args):
    plan = json.load(open(os.path.join(TESTS, f"{args.os}.json")))
    manifest = load_seed_manifest(args.seed_manifest)
    args.seed_values = manifest.get("values", {})
    args.seed_failed = [f"{st.get('name')}: {st.get('error', '')}"[:300]
                        for st in manifest.get("steps", []) if not st.get("ok")]
    if manifest:
        print(f"seed manifest: {len(args.seed_values)} values, {len(args.seed_failed)} failed seed step(s)")
        for f in args.seed_failed:
            print("  SEED FAILED", f)
    specs = [s for s in plan["artifacts"] if not s.get("skip")]
    if args.only:
        specs = [s for s in specs if re.search(args.only, s["name"])]
    os.makedirs(os.path.join(args.out, "zips"), exist_ok=True)
    os.makedirs(os.path.join(args.out, "fixtures"), exist_ok=True)
    baseline_file = os.path.join(TESTS, f"schema_{args.os}.json")
    baseline = json.load(open(baseline_file)) if os.path.exists(baseline_file) else {}

    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.parallel) as ex:
        futs = {ex.submit(collect_one, s, args): s for s in specs}
        for f in concurrent.futures.as_completed(futs):
            s = futs[f]
            try:
                r = f.result()
            except Exception as e:  # never lose the whole report because of one artifact
                r = {"artifact": s["name"], "status": "crash", "duration": 0, "sources": {}, "errors": [repr(e)]}
            r["expect"] = check_expectations(s, r)
            results.append((s, r))
            rows = sum(v["rows"] for v in r["sources"].values())
            miss = [m for _, m, ok, _soft in r["expect"] if not ok]
            print(f"  {r['status']:7} {s['name']:60} {rows:7} rows {r['duration']:7}s"
                  + (f"  MISSING {miss}" if miss else ""), flush=True)
    results.sort(key=lambda x: x[0]["name"])

    schema, failures, warnings, report = {}, [], [], []
    for s, r in results:
        name = s["name"]
        entry = {"artifact": name, "status": r["status"], "duration": r["duration"],
                 "errors": r["errors"][:20], "sources": {}, "expect": r["expect"]}
        if r["status"] != "ok":
            failures.append(f"{name}: {r['status']} {r['errors'][:1]}")
        for src, m, ok, soft in r["expect"]:
            if not ok:
                (warnings if soft else failures).append(
                    f"{src}: expected seed trace '{m}' not found" + (" (best-effort seed step)" if soft else ""))
        for source, info in r["sources"].items():
            schema[source] = {"columns": info["schema"], "duration": r["duration"]}
            base = baseline.get(source, {}).get("columns", {})
            removed = sorted(set(base) - set(info["schema"])) if info["rows"] else []
            added = sorted(set(info["schema"]) - set(base)) if base else []
            changed = sorted(c for c in info["schema"] if c in base and base[c] != "null"
                             and info["schema"][c] not in ("null", base[c]))
            entry["sources"][source] = {"rows": info["rows"], "always_empty": info["always_empty"],
                                        "removed": removed, "added": added, "type_changed": changed}
            if removed:
                failures.append(f"{source}: columns removed vs baseline: {removed}")
            if changed:
                warnings.append(f"{source}: type changed: {[(c, base[c], info['schema'][c]) for c in changed]}")
            if info["always_empty"]:
                warnings.append(f"{source}: always empty: {info['always_empty']}")
            if added:
                warnings.append(f"{source}: new columns: {added}")
        b_dur = max([v.get("duration", 0) for k, v in baseline.items() if k.split("/")[0] == name] or [0])
        if b_dur > 30 and r["duration"] > 3 * b_dur:
            warnings.append(f"{name}: runtime {r['duration']}s vs baseline {b_dur}s")
        if r["errors"]:
            warnings.append(f"{name}: {len(r['errors'])} error log line(s), first: {r['errors'][0][:200]}")
        for row in fixture_rows(s, r):
            fn = os.path.join(args.out, "fixtures", row["_artifact"].split("/")[0] + ".jsonl")
            with open(fn, "a") as fh:
                fh.write(json.dumps(row) + "\n")
        report.append(entry)
    # baseline sources that produced nothing at all this time
    for source in baseline:
        if source.split("/")[0] in {s["name"] for s, _ in results} and source not in schema:
            warnings.append(f"{source}: no rows this run (baseline had rows)")

    known = load_known_artifacts()
    known_hits = [x for x in failures + warnings if x.split(":")[0] in known or x.split(":")[0].split("/")[0] in known]
    failures = [x for x in failures if x not in known_hits]
    warnings = [x for x in warnings if x not in known_hits]

    json.dump(schema, open(os.path.join(args.out, "schema.json"), "w"), indent=1, sort_keys=True)
    json.dump({"failures": failures, "warnings": warnings, "known": known_hits, "artifacts": report},
              open(os.path.join(args.out, "report.json"), "w"), indent=1)
    write_markdown(args, report, failures, warnings, known_hits)
    print(f"\ncollect: {len(results)} artifacts, {len(failures)} failures, {len(warnings)} warnings,"
          f" {len(known_hits)} known")
    for f in failures:
        print("  FAIL", f)
    for k in known_hits:
        print("  KNOWN", k)
    return not failures


def write_markdown(args, report, failures, warnings, known):
    lines = [f"# Artifact test report ({args.os})", ""]
    if getattr(args, "seed_failed", None):
        lines += ["## Failed seed steps (traces of these steps are missing)", ""] + [f"- {f}" for f in args.seed_failed] + [""]
    lines += ["## Failures", ""] + ([f"- {f}" for f in failures] or ["none"]) + [""]
    lines += ["## Warnings", ""] + ([f"- {w}" for w in warnings] or ["none"]) + [""]
    if known:
        lines += ["## Known issues (tests/known_issues.json)", ""] + [f"- {k}" for k in known] + [""]
    lines += ["## Artifacts", "", "| Artifact | Status | Seconds | Source: rows | Expected traces |",
              "|---|---|---|---|---|"]
    for e in report:
        srcs = "<br>".join(f"{k.split('/', 1)[-1] if '/' in k else '(main)'}: {v['rows']}"
                           for k, v in e["sources"].items()) or "-"
        exp = "<br>".join(f"{'ok' if ok else ('missing (soft)' if soft else 'MISSING')} {m}"
                          for _, m, ok, soft in e["expect"]) or "-"
        lines.append(f"| {e['artifact']} | {e['status']} | {e['duration']} | {srcs} | {exp} |")
    open(os.path.join(args.out, "report.md"), "w").write("\n".join(lines) + "\n")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="command", required=True)
    f = sub.add_parser("fetch")
    f.add_argument("--out", required=True)
    c = sub.add_parser("collect")
    c.add_argument("--os", required=True, choices=["linux", "windows"])
    c.add_argument("--velociraptor", required=True)
    c.add_argument("--definitions", required=True)
    c.add_argument("--out", required=True)
    c.add_argument("--only", help="regex: only collect matching artifacts")
    c.add_argument("--timeout", type=int, default=900, help="default timeout per artifact (s)")
    c.add_argument("--parallel", type=int, default=3)
    c.add_argument("--seed-manifest", help="JSON written by the seed script: {\"values\": {...}}")
    args = p.parse_args()
    ok = cmd_fetch(args) if args.command == "fetch" else cmd_collect(args)
    print("RESULT:", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
