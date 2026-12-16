#!/usr/bin/env python3
"""
Automated tests for the KQL mappings against a (lab/dev) ADX cluster.

Uses the Azure CLI login (`az login`) for the token - no Python packages needed.
NOT for production clusters: `deploy --drop` drops every mapped table.

Commands:
  deploy     Deploy all_mappings.kql (statement by statement, errors are reported).
             --drop drops all mapped tables first (keeps RawVelociraptorEvents), needs --yes.
  backfill   Fill every mapped table from RawVelociraptorEvents through its update policy query.
  check      Per mapped table: row count and columns that are ALWAYS empty although the
             table has rows (typical symptom of a renamed Velociraptor output field).
  fixtures   Ingest tests/fixtures/*.jsonl (one Velociraptor result row per line, see
             tests/fixtures/README.md) into RawVelociraptorEvents with a unique FlowId,
             verify every row is routed to its table and no mapped column is empty
             unless listed in the fixture's "_allow_empty", then delete the test rows.
  all        deploy (+ --drop) -> fixtures -> backfill -> check

Exit code 0 = all tests passed, 1 = at least one failure.

Examples:
  python3 helper_scripts/test_mappings.py --cluster https://<lab>.kusto.windows.net --database velo all --drop --yes
  python3 helper_scripts/test_mappings.py --cluster ... --database velo fixtures
  python3 helper_scripts/test_mappings.py fixtures --only '^Linux\\.'   (cluster/database from .adx-lab.json)
  python3 helper_scripts/test_mappings.py --cluster ... --database velo check --json report.json
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lab_config  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAPPINGS_FILE = os.path.join(REPO, "all_mappings.kql")
FIXTURES_DIR = os.path.join(REPO, "tests", "fixtures")
KNOWN_ISSUES_FILE = os.path.join(REPO, "tests", "known_issues.json")
RAW_TABLE = "RawVelociraptorEvents"
META_COLUMNS = {"Artifact", "Organization", "ClientId", "FlowId", "IngestionTime"}


class Kusto:
    def __init__(self, cluster, database):
        self.cluster = cluster.rstrip("/")
        self.database = database
        self.token = None
        self.token_time = 0

    def _token(self):
        # az tokens live ~60 min: refresh every 30 min
        if not self.token or time.time() - self.token_time > 1800:
            self.token = subprocess.run(
                ["az", "account", "get-access-token", "--resource", self.cluster,
                 "--query", "accessToken", "-o", "tsv"],
                capture_output=True, text=True, check=True).stdout.strip()
            self.token_time = time.time()
        return self.token

    def run(self, csl, mgmt=True, retries=5):
        """Returns (rows, columns, error)."""
        url = f"{self.cluster}/v1/rest/{'mgmt' if mgmt else 'query'}"
        body = json.dumps({"db": self.database, "csl": csl}).encode()
        for attempt in range(retries):
            req = urllib.request.Request(url, data=body, headers={
                "Authorization": f"Bearer {self._token()}",
                "Content-Type": "application/json"})
            try:
                data = json.load(urllib.request.urlopen(req, timeout=600))
                t = data["Tables"][0]
                return t["Rows"], [c["ColumnName"] for c in t["Columns"]], None
            except urllib.error.HTTPError as e:
                raw = e.read()
                if e.code in (429, 500, 502, 503, 504) and attempt < retries - 1:
                    time.sleep(2 ** attempt * 2)
                    continue
                try:
                    err = json.loads(raw).get("error", {})
                    msg = err.get("@message") or err.get("message") or str(e)
                except ValueError:
                    msg = f"HTTP {e.code}: {raw[:200]!r}"
                return [], [], msg
            except (urllib.error.URLError, TimeoutError) as e:
                if attempt < retries - 1:
                    time.sleep(2 ** attempt * 2)
                    continue
                return [], [], str(e)
        return [], [], "retries exhausted"

    def scalar(self, csl):
        rows, _, err = self.run(csl, mgmt=False)
        if err:
            raise RuntimeError(err)
        return rows[0][0] if rows else None


def split_statements(kql):
    """Same rules as dev_deploy.py: a statement starts with a '.' command line."""
    def flush(lines):
        while lines and (not lines[-1].strip() or lines[-1].strip().startswith("//")):
            lines.pop()
        return "\n".join(l for l in lines if not l.strip().startswith("//")).strip()
    out, cur = [], []
    for line in kql.splitlines():
        if line.strip().startswith(".") and cur:
            s = flush(cur)
            if s:
                out.append(s)
            cur = [line]
        else:
            cur.append(line)
    s = flush(cur)
    if s:
        out.append(s)
    return out


def mapped_tables(kql):
    return sorted({t for t in re.findall(r"^\.create(?:-merge)? table (\w+)", kql, re.M)
                   if t != RAW_TABLE})


def update_policies(k):
    """[(table, query)] of all enabled update policies."""
    rows, cols, err = k.run(".show table * policy update")
    if err:
        raise RuntimeError(err)
    i_entity, i_policy = cols.index("EntityName"), cols.index("Policy")
    out = []
    for r in rows:
        table = r[i_entity].split(".")[-1].strip("[]")   # "[db].[Table]"
        for p in json.loads(r[i_policy] or "[]"):
            if p.get("IsEnabled") in (True, "True", "true") and p.get("Source") == RAW_TABLE:
                out.append((table, p["Query"]))
    return out


def routes_in_body(body):
    """Artifact values a routing function body selects (`startswith` prefixes as "prefix*")."""
    names = re.findall(r'Artifact\s*==\s*"([^"]+)"', body)
    for group in re.findall(r'Artifact\s+in\s*\(([^)]*)\)', body):
        names += re.findall(r'"([^"]+)"', group)
    names += [p + "*" for p in re.findall(r'Artifact\s+startswith\s+"([^"]+)"', body)]
    return names


def artifact_routes(k):
    """{artifact name: [table, ...]} from the routing function bodies."""
    rows, cols, err = k.run(".show functions | project Name, Body")
    if err:
        raise RuntimeError(err)
    bodies = {r[0]: r[1] for r in rows}
    routes = {}
    for table, query in update_policies(k):
        fn = query.split("(")[0].strip()
        for a in routes_in_body(bodies.get(fn, "")):
            routes.setdefault(a, []).append(table)
    return routes


def tables_for(routes, artifact):
    """Tables of an artifact: exact routes plus `startswith` routes (stored as "prefix*")."""
    tables = list(routes.get(artifact, []))
    for key, ts in routes.items():
        if key.endswith("*") and artifact.startswith(key[:-1]):
            tables += [t for t in ts if t not in tables]
    return tables


def table_columns(k, table):
    rows, _, err = k.run(f"{table} | getschema | project ColumnName", mgmt=False)
    if err:
        raise RuntimeError(err)
    return [r[0] for r in rows]


def empty_columns(k, table, where=""):
    """Columns (without metadata) that are empty in every row; None if no rows."""
    cols = [c for c in table_columns(k, table) if c not in META_COLUMNS]
    expr = ", ".join(f"['{c}']=countif(isnotempty(['{c}']))" for c in cols)
    rows, names, err = k.run(f"{table} {where} | summarize Rows=count(), {expr}", mgmt=False)
    if err:
        raise RuntimeError(err)
    res = dict(zip(names, rows[0]))
    if res.pop("Rows") == 0:
        return None
    return [c for c, n in res.items() if n == 0]


# Raw Timestamp of fixture rows; a mapped Timestamp equal to it means no event time was used.
COLLECTION_TIME = "datetime(2000-01-01)"


def collection_time_rows(k, table, where):
    if "Timestamp" not in table_columns(k, table):
        return 0
    rows, _, err = k.run(f"{table} {where} | where Timestamp == {COLLECTION_TIME} | count", mgmt=False)
    if err:
        raise RuntimeError(err)
    return rows[0][0]


def load_known_issues():
    """{artifact: {column: issue}} from tests/known_issues.json (optional, local file)."""
    if not os.path.exists(KNOWN_ISSUES_FILE):
        return {}
    known = {}
    for issue in json.load(open(KNOWN_ISSUES_FILE)).get("issues", []):
        for col in issue.get("columns", []):
            known.setdefault(issue["artifact"], {})[col] = issue
    return known


def split_known(artifacts, columns, known):
    """Split empty columns into (unexpected, known) for the given artifact names."""
    kn = {}
    for a in artifacts:
        kn.update(known.get(a, {}))
    return [c for c in columns if c not in kn], [c for c in columns if c in kn]


def read_mappings_file(path=MAPPINGS_FILE):
    """all_mappings.kql is built locally (not committed); the release workflow builds the published one."""
    if not os.path.exists(path):
        raise SystemExit(f"{path} not found: build it first with bash helper_scripts/combine_mappings.sh")
    return open(path, encoding="utf-8").read()


# ---------------------------------------------------------------- commands

def cmd_deploy(k, args):
    kql = read_mappings_file()
    failed = 0
    if args.drop:
        if not args.yes:
            print("--drop needs --yes (drops every mapped table on the cluster)")
            return False
        for t in mapped_tables(kql):
            _, _, err = k.run(f".drop table {t} ifexists")
            if err:
                print(f"  FAIL drop {t}: {err[:200]}")
                failed += 1
        print(f"dropped {len(mapped_tables(kql))} mapped tables")
    stmts = split_statements(kql)
    for s in stmts:
        _, _, err = k.run(s)
        if err and s.startswith(".create table") and "already exists" in err.lower():
            continue
        if err:
            failed += 1
            print(f"  FAIL {' '.join(s.split()[:3])}\n       {err[:300]}")
    print(f"deploy: {len(stmts)} statements, {failed} failed")
    return failed == 0


def cmd_backfill(k, args):
    failed = 0
    pols = update_policies(k)
    for table, query in pols:
        _, _, err = k.run(f".set-or-append {table} <| {query}")
        if err:
            failed += 1
            print(f"  FAIL backfill {table}: {err[:300]}")
    print(f"backfill: {len(pols)} policies, {failed} failed")
    return failed == 0


def cmd_check(k, args):
    tables = sorted({t for t, _ in update_policies(k)})
    known = load_known_issues()
    table_artifacts = {}
    for a, ts in artifact_routes(k).items():
        for t in ts:
            table_artifacts.setdefault(t, []).append(a)
    report, problems, with_rows = [], 0, 0
    for t in tables:
        try:
            empty = empty_columns(k, t)
        except RuntimeError as e:
            problems += 1
            report.append({"table": t, "error": str(e)[:300]})
            print(f"  FAIL {t}: {str(e)[:200]}")
            continue
        if empty is None:
            report.append({"table": t, "rows": 0})
            continue
        with_rows += 1
        empty, known_empty = split_known(table_artifacts.get(t, []), empty, known)
        report.append({"table": t, "always_empty": empty, "known": known_empty})
        if known_empty:
            print(f"  KNOWN {t}: {', '.join(known_empty)} (tests/known_issues.json)")
        if empty:
            problems += 1
            print(f"  WARN {t}: always empty: {', '.join(empty)}")
    print(f"check: {len(tables)} tables, {with_rows} with data, {problems} with problems")
    if args.json:
        json.dump(report, open(args.json, "w"), indent=1)
        print(f"report written to {args.json}")
    # always-empty columns are warnings (may be legitimately empty in old data)
    return not any("error" in r for r in report) and (problems == 0 or not args.strict)


def lit(s):
    return "@'" + s.replace("'", "''") + "'"


def cmd_fixtures(k, args):
    files = sorted(glob.glob(os.path.join(FIXTURES_DIR, "*.jsonl")))
    if args.only:
        files = [f for f in files if re.search(args.only, os.path.basename(f))]
    if not files:
        print(f"no fixtures in {FIXTURES_DIR}")
        return False
    marker = f"F.TEST.{uuid.uuid4().hex[:12]}"
    rows = []          # (artifact, row json, allow_empty)
    for f in files:
        for n, line in enumerate(open(f), 1):
            if not line.strip():
                continue
            d = json.loads(line)
            artifact = d.pop("_artifact")
            allow = d.pop("_allow_empty", [])
            coll = bool(d.pop("_collection_time", False))
            rows.append((artifact, json.dumps(d["row"]), allow, f"{os.path.basename(f)}:{n}", coll))
    routes = artifact_routes(k)
    known = load_known_issues()
    vals = ",\n".join(f"{lit(a)}, {lit(r)}" for a, r, _, _, _ in rows)
    csl = (f".set-or-append {RAW_TABLE} <| datatable(A:string, R:string)[\n{vals}\n]\n"
           f"| project IngestionTime=now(), Artifact=A, ClientId='C.TEST', FlowId='{marker}', "
           f"Organization='mappingtest', Hostname='mappingtest01', Timestamp={COLLECTION_TIME}, RawData=parse_json(R)")
    _, _, err = k.run(csl)
    if err:
        print(f"ingest failed: {err[:300]}")
        return False
    print(f"ingested {len(rows)} fixture rows (FlowId {marker})")
    failed = 0
    try:
        # rows of one artifact share the test FlowId: compare with the number of flagged rows
        flagged = {}
        for a, _, _, _, c in rows:
            flagged[a] = flagged.get(a, 0) + (1 if c else 0)
        for artifact, _, allow, where, coll in rows:
            tables = tables_for(routes, artifact)
            if not tables:
                failed += 1
                print(f"  FAIL {artifact} ({where}): no mapping routes this artifact")
                continue
            for t in tables:
                cond = f"| where FlowId == '{marker}' and Artifact == {lit(artifact)}"
                try:
                    empty = empty_columns(k, t, cond)
                except RuntimeError as e:
                    failed += 1
                    print(f"  FAIL {artifact} -> {t}: {str(e)[:200]}")
                    continue
                if empty is None:
                    failed += 1
                    print(f"  FAIL {artifact} -> {t}: row not routed")
                    continue
                bad, known_empty = split_known([artifact], [c for c in empty if c not in allow], known)
                if known_empty:
                    print(f"  KNOWN {artifact} -> {t}: {', '.join(known_empty)} (tests/known_issues.json)")
                if bad:
                    failed += 1
                    print(f"  FAIL {artifact} -> {t}: empty columns {', '.join(bad)}")
                elif not coll and collection_time_rows(k, t, cond) > flagged[artifact]:
                    failed += 1
                    print(f"  FAIL {artifact} -> {t}: Timestamp is the collection time "
                          f"(event time not parsed; set \"_collection_time\": true if there is none)")
                else:
                    print(f"  ok   {artifact} -> {t}")
    finally:
        if not args.keep:
            for t in sorted({t for ts in routes.values() for t in ts} | {RAW_TABLE}):
                k.run(f".delete table {t} records <| {t} | where FlowId == '{marker}'")
            print("test rows deleted" )
    print(f"fixtures: {len(rows)} rows, {failed} failed")
    return failed == 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    lab_config.add_arguments(p)
    p.add_argument("command", choices=["deploy", "backfill", "check", "fixtures", "all"])
    p.add_argument("--drop", action="store_true", help="deploy: drop all mapped tables first")
    p.add_argument("--yes", action="store_true", help="confirm --drop")
    p.add_argument("--keep", action="store_true", help="fixtures: keep the test rows")
    p.add_argument("--only", help="fixtures: regex on the fixture file name")
    p.add_argument("--strict", action="store_true", help="check: always-empty columns fail the run")
    p.add_argument("--json", help="check: write the report to this file")
    args = p.parse_args()
    k = Kusto(args.cluster, args.database)
    steps = {"deploy": [cmd_deploy], "backfill": [cmd_backfill], "check": [cmd_check],
             "fixtures": [cmd_fixtures],
             "all": [cmd_deploy, cmd_fixtures, cmd_backfill, cmd_check]}[args.command]
    ok = True
    for step in steps:
        ok = step(k, args) and ok
    print("RESULT:", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
