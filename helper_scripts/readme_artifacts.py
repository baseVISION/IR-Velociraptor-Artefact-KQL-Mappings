#!/usr/bin/env python3
"""
Generate the "Current Parsed Artifacts" list of README.md from the //ARTIFACT: lines of mappings/*.kql.

An artifact is marked "(⚠️ not yet validated against real sample data)" when it has no fixture row, or
when all its fixture rows are synthetic (`_source` starts with "synthetic") and it is not listed in
coverage/validated_artifacts.txt (artifacts checked against a real collection).

Usage:
  python3 helper_scripts/readme_artifacts.py           print the list
  python3 helper_scripts/readme_artifacts.py --write   replace the list in README.md
"""
import argparse
import glob
import json
import os
import re

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
README = os.path.join(REPO, "README.md")
VALIDATED = os.path.join(REPO, "coverage", "validated_artifacts.txt")
MARK = " (⚠️ not yet validated against real sample data)"
# Work in progress of the maintainer, not part of the published mappings yet.
IGNORE_FILES = {"Windows.Registry.Hunter.kql"}


def split_artifact_line(value):
    """Split a //ARTIFACT: value at commas. Source names may contain commas themselves
    ("SQLiteHunter/Edge Browser Collections_Collections, Items, and Comments"): a part without "." or "/"
    that follows a Name/Source value is joined back to it."""
    out = []
    for part in value.split(","):
        p = part.strip()
        if out and "/" in out[-1] and "." not in p and "/" not in p:
            out[-1] = out[-1] + "," + part.rstrip()
        elif p:
            out.append(p)
    return out


def artifacts(mapping_dir):
    out = set()
    for p in glob.glob(os.path.join(mapping_dir, "*.kql")):
        if os.path.basename(p) in IGNORE_FILES:
            continue
        for line in open(p, encoding="utf-8"):
            m = re.match(r"^//ARTIFACT:\s*(.+?)\s*$", line)
            if m:
                out.update(split_artifact_line(m.group(1)))
    return sorted(out)


def fixture_sources(fixture_dir):
    """Artifact value -> list of _source strings ("" when missing)."""
    src = {}
    for p in glob.glob(os.path.join(fixture_dir, "*.jsonl")):
        for line in open(p, encoding="utf-8"):
            if line.strip():
                d = json.loads(line)
                src.setdefault(d["_artifact"], []).append(d.get("_source", ""))
    return src


def real_collections(path=VALIDATED):
    if not os.path.exists(path):
        return set()
    return {l.strip() for l in open(path, encoding="utf-8") if l.strip() and not l.startswith("#")}


def validated(artifact, src, real=frozenset()):
    if any(artifact == r or artifact.startswith(r + "/") for r in real):
        return True
    rows = [s for a, ss in src.items() if a == artifact or a.startswith(artifact + "/") for s in ss]
    return any(not s.startswith("synthetic") for s in rows)


def render(mapping_dir, fixture_dir):
    src = fixture_sources(fixture_dir)
    real = real_collections()
    return "\n".join(f"- `{a}`" + ("" if validated(a, src, real) else MARK) for a in artifacts(mapping_dir)) + "\n"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    body = render(os.path.join(REPO, "mappings"), os.path.join(REPO, "tests", "fixtures"))
    if not args.write:
        print(body, end="")
        return
    text = open(README, encoding="utf-8").read()
    # the list is the block of "- `...`" lines directly after the "## Current Parsed Artifacts" intro
    new, n = re.subn(r"(## Current Parsed Artifacts\n\n(?:[^\n]+\n\n)?)(?:- `[^\n]*\n)+", lambda m: m.group(1) + body, text, count=1)
    if n != 1:
        raise SystemExit("artifact list not found in README.md")
    open(README, "w", encoding="utf-8").write(new)
    print(f"wrote {body.count(chr(10))} artifacts to README.md")


if __name__ == "__main__":
    main()
