#!/usr/bin/env python3
"""
Layout check of the table create blocks in mappings/*.kql and Ingress_Setup_RawVelociraptorEvents.kql.

The forensicparser deploy (infra/scripts/setup-adx.sh) does not run the create statements one by one:
it parses the column lists out of the files and creates all tables in one bulk
`.create-merge tables ... with (folder="Velociraptor")`. Its parser relies on this layout:

    .create table <Name> (            header, or `.create-merge table <Name> (`
        <Column>: <type>,             one column per line, nothing else (no comments)
        <Column>: <type>
    )                                 closing line, exactly `)`

A block that breaks the layout would be skipped or cut short there, without an error.

Usage: python3 helper_scripts/check_create_blocks.py [FILE ...]   (default: all files above)
Exit code 0 = clean, 1 = findings.
"""
import glob
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HEADER = re.compile(r"^\.create(-merge)? table \w+ \($")
COLUMN = re.compile(r"^\s+\w+\s*:\s*\w+\s*,?\s*$")
ANY_CREATE = re.compile(r"\.create(-merge)?\s+tables?\b")


def check_text(text, name):
    errors = []
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if not ANY_CREATE.search(line):
            i += 1
            continue
        if not HEADER.match(line):
            errors.append(f"{name}:{i + 1}: create header not `.create[-merge] table <Name> (`: {line.strip()}")
            i += 1
            continue
        start, i, columns = i, i + 1, 0
        while i < len(lines) and not lines[i].startswith(")"):
            if COLUMN.match(lines[i]):
                columns += 1
            else:
                errors.append(f"{name}:{i + 1}: not a `<Column>: <type>` line inside create block: {lines[i].strip()}")
            i += 1
        if i == len(lines):
            errors.append(f"{name}:{start + 1}: create block has no closing `)` line")
            break
        if lines[i].rstrip() != ")":
            errors.append(f"{name}:{i + 1}: closing line of create block is not exactly `)`: {lines[i].strip()}")
        if columns == 0:
            errors.append(f"{name}:{start + 1}: create block has no columns")
        i += 1
    return errors


def default_files():
    return sorted(glob.glob(os.path.join(REPO, "mappings", "*.kql"))) + [
        os.path.join(REPO, "Ingress_Setup_RawVelociraptorEvents.kql")]


def main(argv):
    files = argv or default_files()
    errors = []
    for f in files:
        with open(f, encoding="utf-8") as fh:
            errors += check_text(fh.read(), os.path.relpath(f, REPO))
    for e in errors:
        print(e)
    print(f"{len(files)} file(s), {len(errors)} finding(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
