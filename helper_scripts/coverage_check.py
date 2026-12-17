#!/usr/bin/env python3
"""
Coverage check: every artifact in coverage/artifact_inventory.tsv is mapped, deferred or out of
scope, every routed artifact of mappings/*.kql is in the inventory, and every source of a mapped
multi-source artifact (column source_names, "|"-separated) is routed, unless the column
unrouted_sources lists it ("Source=reason;Source2=reason").

Usage:
  python3 helper_scripts/coverage_check.py            print problems (exit 1 if any)
  python3 helper_scripts/coverage_check.py --write-md regenerate coverage/deferred_mappings.md
"""
import argparse
import csv
import glob
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_fixtures import parse_mapping  # noqa: E402
from test_mappings import routes_in_body  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INVENTORY = os.path.join(REPO, "coverage", "artifact_inventory.tsv")
DEFERRED_MD = os.path.join(REPO, "coverage", "deferred_mappings.md")
# Work in progress of the maintainer, not part of the published mappings yet.
IGNORE_FILES = set()  # mapping files that are work in progress (not published yet)


def read_inventory(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def routes(mapping_dir):
    out = set()
    for p in glob.glob(os.path.join(mapping_dir, "*.kql")):
        if os.path.basename(p) in IGNORE_FILES:
            continue
        functions, policies, _ = parse_mapping(open(p, encoding="utf-8").read())
        for _, fn, _ in policies:
            out.update(routes_in_body(functions.get(fn, "")))
    return out


def _covers(route, name):
    """True if a routed Artifact value belongs to the inventory artifact name."""
    if route == name or route.split("/")[0] == name:
        return True
    if route.endswith("*"):
        prefix = route[:-1]
        return name.startswith(prefix) or prefix.startswith(name + "/")
    return False


def _covers_source(route, name, src):
    """True if a routed Artifact value covers source src of artifact name."""
    full = f"{name}/{src}"
    if route in (full, name):
        return True
    return route.endswith("*") and full.startswith(route[:-1])


def check(mapping_dir, inventory_path):
    errors = []
    rs = routes(mapping_dir)
    inv = read_inventory(inventory_path)
    names = [r["artifact"] for r in inv]
    for r in inv:
        if r["status"] == "todo":
            errors.append(f"todo: {r['artifact']} ({r['origin']}) is neither mapped, deferred nor out of scope")
        elif r["status"] == "mapped" and not any(_covers(x, r["artifact"]) for x in rs):
            errors.append(f"{r['artifact']}: status mapped but no route in mappings/")
        elif r["status"] == "mapped":
            skip = {kv.split("=", 1)[0].strip() for kv in (r.get("unrouted_sources") or "").split(";") if kv.strip()}
            for src in filter(None, (r.get("source_names") or "").split("|")):
                if src not in skip and not any(_covers_source(x, r["artifact"], src) for x in rs):
                    errors.append(f"{r['artifact']}/{src}: source not routed (map it or list it in unrouted_sources)")
    for x in sorted(rs):
        if not any(_covers(x, n) for n in names):
            errors.append(f"{x}: routed in mappings/ but not in the inventory")
    return errors


def deferred_markdown(inventory_path):
    inv = read_inventory(inventory_path)
    lines = ["# Deferred and out-of-scope artifacts", "",
             "Generated from `coverage/artifact_inventory.tsv` by `helper_scripts/coverage_check.py --write-md`.",
             "", "## Deferred", "",
             "Mapping these would need guessing. The last column says what is needed to map them.", "",
             "| Artifact | Reason | What is needed |", "|---|---|---|"]
    for r in sorted(inv, key=lambda r: r["artifact"]):
        if r["status"] == "deferred":
            lines.append(f"| {r['artifact']} | {r['reason']} | {r['what_is_needed']} |")
    lines += ["", "## Out of scope", "",
              "These artifacts emit no rows worth analysing in ADX (collection, upload, remediation, "
              "server or development helpers).", "", "| Artifact | Origin | Reason |", "|---|---|---|"]
    for r in sorted(inv, key=lambda r: r["artifact"]):
        if r["status"] == "out-of-scope":
            lines.append(f"| {r['artifact']} | {r['origin']} | {r['reason']} |")
    return "\n".join(lines) + "\n"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--write-md", action="store_true")
    args = p.parse_args()
    if args.write_md:
        open(DEFERRED_MD, "w", encoding="utf-8").write(deferred_markdown(INVENTORY))
        print(f"wrote {DEFERRED_MD}")
    errors = check(os.path.join(REPO, "mappings"), INVENTORY)
    for e in errors:
        print(e)
    print(f"{len(errors)} problem(s)")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
