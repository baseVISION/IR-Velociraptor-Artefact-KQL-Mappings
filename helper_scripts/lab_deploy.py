#!/usr/bin/env python3
"""
Deploy single mapping files to a LAB/DEV ADX database (not for production).

Builds the same script the customer update package uses (make_adx_update.py: tables,
functions, update policies; no .drop/.delete) and runs it as one `.execute database script`.
Prints the result per command; exit 1 if any command did not complete.

Usage:
  python3 helper_scripts/lab_deploy.py mappings/A.kql mappings/B.kql
  python3 helper_scripts/lab_deploy.py --cluster https://<lab>.kusto.windows.net --database <db> mappings/A.kql

Cluster and database default to .adx-lab.json (see helper_scripts/lab_config.py).
Uses the Azure CLI login (`az login`).
"""
import argparse
import collections
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lab_config  # noqa: E402
from test_mappings import Kusto  # noqa: E402

REPO = lab_config.REPO


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    lab_config.add_arguments(p)
    p.add_argument("files", nargs="+", help="mapping files")
    p.add_argument("--keep", help="also keep the generated scripts in this directory")
    args = p.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        out = args.keep or tmp
        subprocess.run([sys.executable, os.path.join(REPO, "helper_scripts", "make_adx_update.py"),
                        "--files", *args.files, "--out", out], check=True, cwd=REPO, stdout=subprocess.DEVNULL)
        script = open(os.path.join(out, "1_deploy_mapping_fixes.kql"), encoding="utf-8").read()
    rows, cols, err = Kusto(args.cluster, args.database).run(script)
    if err:
        print("ERROR", err[:1000])
        sys.exit(1)
    ir, ic, irs = cols.index("Result"), cols.index("CommandText"), cols.index("Reason")
    results = collections.Counter(r[ir] for r in rows)
    print(dict(results))
    for r in rows:
        if r[ir] != "Completed":
            print(" ", r[ic][:90].replace("\n", " "), "|", (r[irs] or "")[:400])
    sys.exit(0 if set(results) == {"Completed"} else 1)


if __name__ == "__main__":
    main()
