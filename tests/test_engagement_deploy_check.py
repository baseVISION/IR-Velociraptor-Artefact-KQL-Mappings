"""Tests for helper_scripts/engagement_deploy_check.py: replays the case setup deploy."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "helper_scripts"))
from engagement_deploy_check import deploy_files, failures, script_for  # noqa: E402


def test_deploy_order_is_ingress_then_mappings_then_analysis_in_byte_order(tmp_path):
    for p in ("Ingress_Setup_RawVelociraptorEvents.kql", "mappings/b.kql", "mappings/B.kql", "mappings/a.kql",
              "mappings/sub/c.kql", "analysis/z.kql", "analysis/a.kql", "mappings/notes.txt"):
        f = tmp_path / p
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(".show version\n")
    rel = [os.path.relpath(p, tmp_path) for p in deploy_files(str(tmp_path))]
    assert rel == ["Ingress_Setup_RawVelociraptorEvents.kql", "mappings/B.kql", "mappings/a.kql", "mappings/b.kql",
                   "mappings/sub/c.kql", "analysis/a.kql", "analysis/z.kql"]


def test_script_strips_comment_and_blank_lines_like_setup_adx():
    text = "// header\n.create table T (A: string)\n\n   // indented comment\n.create-or-alter function F() { T | where A != 'x // y' }\n"
    assert script_for(text) == (".execute database script with (continueOnErrors=true) <|\n"
                                ".create table T (A: string)\n"
                                ".create-or-alter function F() { T | where A != 'x // y' }")


def test_script_for_comment_only_file_is_none():
    assert script_for("// nothing\n\n") is None


def test_failures_ignore_already_exists():
    cols = ["OperationId", "CommandType", "CommandText", "Result", "Reason"]
    rows = [["1", "TableCreate", ".create table T", "Completed", ""],
            ["2", "TableCreate", ".create table U", "Failed", "Entity 'U' already exists"],
            ["3", "FunctionCreateOrAlter", ".create-or-alter function F", "Failed", "Semantic error: 'X' not found"]]
    assert failures(rows, cols) == [(".create-or-alter function F", "Semantic error: 'X' not found")]


def test_free_cluster_limit_is_a_warning_not_a_failure():
    from engagement_deploy_check import split_free_cluster
    fails = [(".alter table R policy streamingingestion enable", "Command is not enabled in the current deployment mode."),
             (".create-or-alter function F", "Semantic error")]
    real, free = split_free_cluster(fails)
    assert real == [fails[1]] and free == [fails[0]]
