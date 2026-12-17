import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "helper_scripts"))

from check_create_blocks import check_text, default_files, main  # noqa: E402

GOOD = """//ARTIFACT: X
.create table T (
    Timestamp: datetime,
    Name: string
)

.create-merge table U (
    A: long,
    B: dynamic
)

.create-or-alter function RouteT() {
    RawVelociraptorEvents | where Artifact == "X" // not a create block
}
"""


def test_good_layout():
    assert check_text(GOOD, "f.kql") == []


def test_one_line_create():
    errs = check_text(".create table T (A: string)\n", "f.kql")
    assert len(errs) == 1 and "header" in errs[0]


def test_folder_on_closing_line():
    errs = check_text('.create table T (\n    A: string\n) with (folder="Velociraptor")\n', "f.kql")
    assert len(errs) == 1 and "exactly `)`" in errs[0]


def test_comment_inside_block():
    errs = check_text(".create table T (\n    // note\n    A: string\n)\n", "f.kql")
    assert len(errs) == 1 and ":2:" in errs[0]


def test_two_columns_on_one_line():
    errs = check_text(".create table T (\n    A: string, B: long\n)\n", "f.kql")
    assert errs and ":2:" in errs[0]


def test_unterminated_block():
    errs = check_text(".create table T (\n    A: string\n", "f.kql")
    assert len(errs) == 1 and "closing" in errs[0]


def test_bulk_create_tables_flagged():
    errs = check_text(".create-merge tables T (A: string)\n", "f.kql")
    assert len(errs) == 1


def test_repo_files_clean(capsys):
    assert main([]) == 0
    assert len(default_files()) > 1
