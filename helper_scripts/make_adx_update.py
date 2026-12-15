#!/usr/bin/env python3
"""Build a manual update for an existing ADX database (e.g. one with case data).

Takes the mapping files that changed between a git ref and HEAD (or --files) and writes:

  1_deploy_mapping_fixes.kql    .execute database script: tables, functions, update policies
  2_backfill_missing_flows.kql  routes raw rows that never reached their table; only
                                (FlowId, Artifact) pairs missing in the table -> no duplicates
  README.txt                    how to run it in the ADX web UI, list of tables

Paste each .kql file into the ADX web UI, select all, Run - no Python / PowerShell needed on
the customer side. The scripts contain no .drop / .delete. Tables are created with the
statement of the mapping file: use `.create-merge table` in a mapping when columns were
added (new columns must be the LAST columns, .create-merge appends them).

Usage:
  python3 helper_scripts/make_adx_update.py --since v1.2.3 --out /path/to/dir
  python3 helper_scripts/make_adx_update.py --files mappings/A.kql mappings/B.kql --out dir
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def git(*args):
    return subprocess.run(["git", "-C", REPO, *args], capture_output=True, text=True, check=True).stdout


def statements(kql):
    """Commands of a mapping file (a command starts with '.' at line start), comments dropped:
    ADX rejects // lines in front of .execute database script."""
    out = []
    for part in re.split(r"\n(?=\.)", "\n" + kql):
        lines = [l for l in part.splitlines() if l.strip() and not l.lstrip().startswith("//")]
        text = "\n".join(lines).strip()
        if text.startswith("."):
            out.append(text)
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--since", help="git ref: take mapping files changed since then (committed state of HEAD)")
    g.add_argument("--files", nargs="+", help="mapping files (working tree)")
    p.add_argument("--out", required=True)
    args = p.parse_args()

    if args.since:
        files = git("diff", "--name-only", "--diff-filter=AM", args.since, "HEAD", "--", "mappings").split()
        new = set(git("diff", "--name-only", "--diff-filter=A", args.since, "HEAD", "--", "mappings").split())
        read = lambda f: git("show", "HEAD:" + f)
        origin = f"changes {args.since}..{git('rev-parse', '--short', 'HEAD').strip()}"
    else:
        files, new = args.files, set()
        read = lambda f: open(os.path.join(REPO, f) if not os.path.isabs(f) else f).read()
        origin = "selected files"
    if not files:
        print("no mapping files changed")
        return 1

    cmds, routes = [], []
    for f in files:
        for st in statements(read(f)):
            cmds.append(st)
            m = re.match(r"\.alter table (\S+) policy update\s+@'(.*)'$", st, re.S)
            if m:
                for pol in json.loads(m.group(2)):
                    routes.append((m.group(1), pol["Query"]))
    tables = sorted({t for t, _ in routes})
    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "1_deploy_mapping_fixes.kql"), "w", newline="\r\n") as fh:
        fh.write(".execute database script with (ContinueOnErrors=true) <|\n" + "\n".join(cmds) + "\n")
    with open(os.path.join(args.out, "2_backfill_missing_flows.kql"), "w", newline="\r\n") as fh:
        fh.write(".execute database script with (ContinueOnErrors=true) <|\n")
        for t, q in routes:
            fh.write(f".set-or-append {t} <| {q} | join kind=leftanti ({t} | distinct FlowId, Artifact) on FlowId, Artifact\n")
    readme = f"""Velociraptor KQL mapping update - manual install into an existing ADX database
Generated {datetime.date.today()} from the KQL mapping repo ({origin}).

Contents
  1_deploy_mapping_fixes.kql   {len(files)} mapping files ({len(new) or 'n/a'} new), {len(tables)} tables:
                               creates missing tables / columns, replaces routing functions and update policies
  2_backfill_missing_flows.kql routes raw rows that never reached their table
                               (new mappings, renamed artifact sources)

Safe for a database with case data
  - no .drop, no .delete; existing columns are not changed
  - the backfill appends only (FlowId, Artifact) combinations missing in the table:
    no duplicates, existing rows stay as they are, it can be run again
  - replaced: the Route...() functions and update policies of the tables below
    (manual changes to exactly these in this database would be lost)

How (ADX web UI, database admin)
  1. Select the database on the left.
  2. Paste 1_deploy_mapping_fixes.kql, Ctrl+A, Run. Every result row must show Result = Completed.
  3. Same with 2_backfill_missing_flows.kql (can take minutes, each line reads RawVelociraptorEvents).
  Do not add comment lines (//) before .execute - ADX then rejects the whole script.

Not changed: rows already in a table keep their old values.

Tables
""" + "\n".join("  " + t for t in tables) + "\n"
    with open(os.path.join(args.out, "README.txt"), "w", newline="\r\n") as fh:
        fh.write(readme)
    print(f"{len(files)} files, {len(cmds)} commands, {len(tables)} tables, {len(routes)} routes -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
