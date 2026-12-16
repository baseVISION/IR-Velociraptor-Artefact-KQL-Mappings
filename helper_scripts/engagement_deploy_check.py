#!/usr/bin/env python3
"""
Replay the case setup deploy against a LAB database: the same files, order and requests as the case
setup script uses for a new case database.

What the case setup does with this repository (a `git clone --depth=1` of main):
  1   Ingress_Setup_RawVelociraptorEvents.kql
  2   every mappings/**/*.kql, one request per file, in `find | sort` order
  3   every analysis/**/*.kql, one request per file
  4   optionally further analysis functions from another .kql file (pass --extra to include it)
Each file: whole-line comments and blank lines removed, sent as
`.execute database script with (continueOnErrors=true) <| ...`; a failed command counts unless its reason
says "already exists".

The check takes the files of a git ref (default HEAD, i.e. what is committed, like the clone), runs the deploy
on an empty database and then a second time (a redeploy of an active case must also succeed).

Usage:
  python3 helper_scripts/engagement_deploy_check.py --database <lab-db> --reset --yes [--ref main] [--extra other_functions.kql]

--reset drops every table and function in the database first (lab databases only), needs --yes.
Cluster and database default to .adx-lab.json. Exit 1 when any command failed.
"""
import argparse
import os
import re
import subprocess
import sys
import tarfile
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lab_config  # noqa: E402

REPO = lab_config.REPO
INGRESS = "Ingress_Setup_RawVelociraptorEvents.kql"
COMMENT_OR_BLANK = re.compile(r"^\s*(//.*)?$")


def deploy_files(root):
    """Files in the order the case setup runs them (find | sort, byte order)."""
    out = [os.path.join(root, INGRESS)]
    for sub in ("mappings", "analysis"):
        found = []
        for d, _, files in os.walk(os.path.join(root, sub)):
            found += [os.path.join(d, f) for f in files if f.endswith(".kql")]
        out += sorted(found, key=lambda p: p.encode())
    return out


def script_for(text):
    """The request the case setup sends for one file, None when nothing is left after stripping."""
    body = "\n".join(line for line in text.split("\n") if not COMMENT_OR_BLANK.match(line))
    if not body.strip():
        return None
    return ".execute database script with (continueOnErrors=true) <|\n" + body


def failures(rows, cols):
    """[(command text, reason)] of failed commands, "already exists" excluded (as in the case setup)."""
    ir, ic, irs = cols.index("Result"), cols.index("CommandText"), cols.index("Reason")
    out = []
    for r in rows:
        reason = r[irs] or ""
        if r[ir] == "Failed" and not re.search(r"already exists|entityalreadyexists", reason, re.I):
            out.append((r[ic], reason))
    return out


def split_free_cluster(fails):
    """-> (real failures, free-cluster limits). The free ADX cluster rejects some policies (streaming ingestion)
    with "not enabled in the current deployment mode"; engagement clusters accept them."""
    free = [f for f in fails if "not enabled in the current deployment mode" in f[1]]
    return [f for f in fails if f not in free], free


def export_ref(ref, dest):
    """Committed files of ref (like the clone in the case setup)."""
    archive = subprocess.run(["git", "-C", REPO, "archive", "--format=tar", ref], check=True, capture_output=True).stdout
    tar_path = os.path.join(dest, "src.tar")
    with open(tar_path, "wb") as f:
        f.write(archive)
    with tarfile.open(tar_path) as t:
        t.extractall(os.path.join(dest, "src"), filter="data")
    return os.path.join(dest, "src")


def reset(k):
    rows, _, err = k.run(".show tables | project TableName")
    if err:
        raise SystemExit(f"show tables: {err}")
    tables = [r[0] for r in rows]
    for i in range(0, len(tables), 200):
        _, _, err = k.run(".drop tables (" + ", ".join(f"['{t}']" for t in tables[i:i + 200]) + ") ifexists")
        if err:
            raise SystemExit(f"drop tables: {err}")
    rows, _, err = k.run(".show functions | project Name")
    if err:
        raise SystemExit(f"show functions: {err}")
    for (name,) in rows:
        _, _, err = k.run(f".drop function ['{name}'] ifexists")
        if err:
            raise SystemExit(f"drop function {name}: {err}")
    print(f"reset: dropped {len(tables)} tables and {len(rows)} functions")


def deploy(k, files, root):
    failed = 0
    for path in files:
        rel = os.path.relpath(path, root) if path.startswith(root) else path
        script = script_for(open(path, encoding="utf-8").read())
        if script is None:
            continue
        rows, cols, err = k.run(script)
        if err:
            print(f"  FAIL {rel}: {err[:400]}")
            failed += 1
            continue
        real, free = split_free_cluster(failures(rows, cols))
        for cmd, reason in free:
            print(f"  WARN {rel}: {' '.join(cmd.split()[:6])} | {reason[:200]} (free cluster limit)")
        for cmd, reason in real:
            print(f"  FAIL {rel}: {' '.join(cmd.split()[:4])} | {reason[:400]}")
            failed += 1
    return failed


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    lab_config.add_arguments(p)
    p.add_argument("--ref", default="HEAD", help="git ref to deploy (default HEAD; engagements use main)")
    p.add_argument("--extra", help="another .kql file to run after analysis/ (step 4)")
    p.add_argument("--reset", action="store_true", help="drop all tables and functions first (lab only)")
    p.add_argument("--yes", action="store_true")
    p.add_argument("--once", action="store_true", help="skip the redeploy pass")
    args = p.parse_args()
    from test_mappings import Kusto
    k = Kusto(args.cluster, args.database)
    if args.reset:
        if not args.yes:
            raise SystemExit("--reset drops every table and function in the database, add --yes")
        reset(k)
    with tempfile.TemporaryDirectory() as tmp:
        root = export_ref(args.ref, tmp)
        files = deploy_files(root) + ([os.path.abspath(args.extra)] if args.extra else [])
        total = 0
        for n in (1,) if args.once else (1, 2):
            f = deploy(k, files, root)
            print(f"pass {n} ({'fresh' if n == 1 else 'redeploy'}): {len(files)} files, {f} failed command(s)")
            total += f
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
