#!/usr/bin/env python3
"""
Rule names of Windows.Registry.Hunter used by the typed tables (mappings/Windows.Registry.Hunter.kql)
and the Registry Hunter legs of the analysis functions.

The typed tables select Results rows by rule name (RawData.Description) or category. A rule that is
renamed or removed upstream would silently leave its table empty, so every name used here is checked
against coverage/registry_hunter_rules.tsv, the rule list of the published Registry Hunter.

Commands:
  check    (default) every rule name / prefix / category used in the KQL exists in the list; exit 1 if not.
           Offline, no dependencies (run by tests/test_registry_hunter_rules.py in CI).
  update   download the published Registry Hunter (URL from tests/artifact_tests/sources.json),
           write coverage/registry_hunter_rules.tsv and run check. Needs PyYAML.
           --zip <file> uses a downloaded Windows.Registry.Hunter.zip instead.

How names are matched (same semantics as the KQL):
  Rule == "x" / Rule in ("x", ...)          exact rule name
  Rule startswith "x"                       at least one rule name starts with x
  RuleKey_ == "x" / RuleKey_ in (...)       x = the part of a rule name before ":" (long RECmd names)
  Category in (...)                         category exists
"""
import argparse
import datetime
import hashlib
import io
import json
import os
import re
import sys
import urllib.request
import zipfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RULES_TSV = os.path.join(REPO, "coverage", "registry_hunter_rules.tsv")
MAPPING = os.path.join(REPO, "mappings", "Windows.Registry.Hunter.kql")
TIMELINE = os.path.join(REPO, "analysis", "Windows.Supertimeline.Timeline.kql")
SOURCES = os.path.join(REPO, "tests", "artifact_tests", "sources.json")
# Registry Hunter part of the timeline (other legs have their own Rule columns)
TIMELINE_START = "// Windows.Registry.Hunter (typed tables of the Results source)"
TIMELINE_END = "// EXCLUDED: WindowsSystemPowershellPSReadline"

USE = re.compile(r'\b(Rule|RuleKey_|Category)\s*(==|startswith|in)\s*(\([^)]*\)|"[^"]*")', re.S)
STRING = re.compile(r'"([^"]*)"')


def load_rules(path=RULES_TSV):
    """[(category, rule name)] from the TSV (lines starting with # are comments)."""
    rules = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.startswith("#") or not line.strip():
                continue
            cat, name = line.rstrip("\n").split("\t", 1)
            rules.append((cat, name))
    return rules


def kql_sources():
    """{label: KQL text} of the parts that select Registry Hunter rows."""
    out = {}
    if os.path.exists(MAPPING):
        out[os.path.relpath(MAPPING, REPO)] = open(MAPPING, encoding="utf-8").read()
    if os.path.exists(TIMELINE):
        text = open(TIMELINE, encoding="utf-8").read()
        if TIMELINE_START in text:
            start = text.index(TIMELINE_START)
            end = text.index(TIMELINE_END, start) if TIMELINE_END in text[start:] else len(text)
            out[os.path.relpath(TIMELINE, REPO)] = text[start:end]
    return out


def uses(text):
    """[(kind, op, value)] of every rule name / category comparison in the text."""
    found = []
    for kind, op, rhs in USE.findall(text):
        for value in STRING.findall(rhs):
            found.append((kind, op, value))
    return found


def rule_key(name):
    return name.split(":")[0].strip()


def check(rules=None, sources=None):
    """List of problems (empty = every name used in the KQL exists upstream)."""
    rules = load_rules() if rules is None else rules
    sources = kql_sources() if sources is None else sources
    names = {n for _, n in rules}
    keys = {rule_key(n) for n in names}
    cats = {c for c, _ in rules}
    problems = []
    for label, text in sources.items():
        for kind, op, value in uses(text):
            if kind == "Category":
                ok = value in cats
            elif kind == "RuleKey_":
                ok = value in keys
            elif op == "startswith":
                ok = any(n.startswith(value) for n in names)
            else:
                ok = value in names
            if not ok:
                problems.append(f"{label}: {kind} {op} \"{value}\" matches no rule of the published Registry Hunter")
    return problems


def update(zip_path=None):
    import yaml  # only needed here
    if zip_path:
        data = open(zip_path, "rb").read()
        source = os.path.basename(zip_path)
    else:
        packs = json.load(open(SOURCES, encoding="utf-8"))["packs"]
        url = next(p["url"] for p in packs if p["name"] == "RegistryHunter")
        with urllib.request.urlopen(url, timeout=120) as r:
            data = r.read()
        source = url
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        rules = yaml.safe_load(z.read("rules.txt"))
    pairs = sorted({(str(r["Category"]), str(r["Description"])) for r in rules})
    with open(RULES_TSV, "w", encoding="utf-8") as f:
        f.write(f"# Windows.Registry.Hunter rule list (Category<TAB>Description) - written by helper_scripts/registry_hunter_rules.py update\n")
        f.write(f"# source: {source}\n")
        f.write(f"# downloaded: {datetime.date.today().isoformat()}  zip sha256: {hashlib.sha256(data).hexdigest()}\n")
        f.write(f"# {len(rules)} rules, {len(pairs)} distinct (Category, Description)\n")
        for cat, name in pairs:
            f.write(f"{cat}\t{name}\n")
    print(f"wrote {os.path.relpath(RULES_TSV, REPO)}: {len(pairs)} rule names")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("command", nargs="?", default="check", choices=["check", "update"])
    p.add_argument("--zip", help="local Windows.Registry.Hunter.zip for update")
    args = p.parse_args()
    if args.command == "update":
        update(args.zip)
    problems = check()
    for x in problems:
        print(x)
    print(f"{len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
