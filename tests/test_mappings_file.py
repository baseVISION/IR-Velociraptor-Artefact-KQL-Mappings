"""all_mappings.kql is a local build (and a release asset), not a committed file."""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "helper_scripts"))
from test_mappings import read_mappings_file  # noqa: E402


def test_missing_build_explains_how_to_create_it(tmp_path):
    with pytest.raises(SystemExit) as e:
        read_mappings_file(str(tmp_path / "all_mappings.kql"))
    assert "combine_mappings.sh" in str(e.value)


def test_existing_build_is_read(tmp_path):
    f = tmp_path / "all_mappings.kql"
    f.write_text(".create table T (A: string)\n")
    assert read_mappings_file(str(f)).startswith(".create table")
