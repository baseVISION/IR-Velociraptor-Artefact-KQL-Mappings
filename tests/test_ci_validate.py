"""Tests for helper_scripts/ci_validate.py: real CI collections mark mapped sources as validated."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "helper_scripts"))
from ci_validate import merge, validate  # noqa: E402

MAPPING = """//ARTIFACT: Test.Art
.create table TestArt (Timestamp: datetime, Name: string, Size: long, Helper_: string)
.create-or-alter function RouteTestArt() {
    RawVelociraptorEvents
    | where Artifact == "Test.Art"
    | extend Name = tostring(RawData.Name), Size = tolong(RawData.Stat.Size), Timestamp = todatetime(RawData.Mtime)
    | project Timestamp, Name, Size
}
.alter table TestArt policy update @'[{"IsEnabled": true, "Source": "RawVelociraptorEvents", "Query": "RouteTestArt()", "IsTransactional": false}]'
"""
WILD = MAPPING.replace("Test.Art", "Test.Wild").replace('Artifact == "Test.Wild"', 'Artifact startswith "Test.Wild/"') \
    .replace("TestArt", "TestWild")
INFO = {"os": "linux", "run": "123", "date": "2026-12-16", "velociraptor": "v0.77.4"}


def mapdir(tmp_path, text=MAPPING, name="Test.Art.kql"):
    d = tmp_path / "mappings"
    d.mkdir(exist_ok=True)
    (d / name).write_text(text)
    return str(d)


def test_all_keys_present_marks_source_validated(tmp_path):
    ok, drift = validate(mapdir(tmp_path), {"Test.Art": {"columns": {"Name": "string", "Stat": "object", "Mtime": "string"}}},
                         {"Test.Art": 4}, INFO)
    assert drift == []
    assert {k: v for k, v in ok["Test.Art"].items() if k != "mapping"} == dict(INFO, rows=4)


def test_missing_key_is_drift_and_not_validated(tmp_path):
    ok, drift = validate(mapdir(tmp_path), {"Test.Art": {"columns": {"Name": "string", "Mtime": "string"}}}, {"Test.Art": 4}, INFO)
    assert "Test.Art" not in ok
    assert len(drift) == 1 and "Size" in drift[0] and "Stat.Size" in drift[0]


def test_timestamp_key_missing_is_drift(tmp_path):
    ok, drift = validate(mapdir(tmp_path), {"Test.Art": {"columns": {"Name": "string", "Stat": "object"}}},
                         {"Test.Art": 1}, INFO)
    assert "Test.Art" not in ok and any("Mtime" in d for d in drift)


def test_zero_rows_is_no_evidence(tmp_path):
    ok, drift = validate(mapdir(tmp_path), {"Test.Art": {"columns": {}}}, {"Test.Art": 0}, INFO)
    assert ok == {} and drift == []


def test_unmapped_source_is_ignored(tmp_path):
    ok, drift = validate(mapdir(tmp_path), {"Other.Art": {"columns": {"X": "string"}}}, {"Other.Art": 3}, INFO)
    assert ok == {} and drift == []


def test_wildcard_route_matches_sources(tmp_path):
    ok, drift = validate(mapdir(tmp_path, WILD, "Test.Wild.kql"),
                         {"Test.Wild/One": {"columns": {"Name": "string", "Stat": "object", "Mtime": "string"}}}, {"Test.Wild/One": 2}, INFO)
    assert "Test.Wild/One" in ok and drift == []


def test_known_issue_column_is_not_drift(tmp_path):
    known = {"Test.Art": {"Size": {"artifact": "Test.Art", "columns": ["Size"], "reason": "data dependent"}}}
    ok, drift = validate(mapdir(tmp_path), {"Test.Art": {"columns": {"Name": "string", "Mtime": "string"}}}, {"Test.Art": 4}, INFO, known)
    assert "Test.Art" in ok and drift == []


def test_merge_keeps_old_evidence_and_drops_drifted_sources():
    old = {"A": dict(INFO, rows=1, run="1"), "B": dict(INFO, rows=1, run="1"), "C": dict(INFO, rows=1, run="1")}
    new = {"A": dict(INFO, rows=9, run="2", velociraptor="v0.78.0")}
    merged = merge(old, new, drifted={"B"}, current=None)
    assert merged["A"]["run"] == "2"          # newer evidence replaces
    assert "B" not in merged                   # real data no longer matches the mapping
    assert merged["C"]["run"] == "1"           # not collected this time: evidence stays
    assert list(merged) == sorted(merged)      # stable file order


def test_cli_writes_json(tmp_path):
    import subprocess
    rep = tmp_path / "linux"
    rep.mkdir()
    (rep / "report.json").write_text(json.dumps({"artifacts": [
        {"artifact": "Test.Art", "status": "ok", "sources": {"Test.Art": {"rows": 2}}}]}))
    (rep / "schema.json").write_text(json.dumps({"Test.Art": {"columns": {"Name": "string", "Stat": "object", "Mtime": "string"}}}))
    out = tmp_path / "validated_ci.json"
    script = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "helper_scripts", "ci_validate.py")
    p = subprocess.run([sys.executable, script, "--mappings", mapdir(tmp_path), "--report-dir", str(rep),
                        "--os", "linux", "--run", "123", "--date", "2026-12-16", "--velociraptor", "v0.77.4",
                        "--known", str(tmp_path / "none.json"), "--out", str(out)], capture_output=True, text=True)
    assert p.returncode == 0, p.stderr
    got = json.loads(out.read_text())
    assert {k: v for k, v in got["Test.Art"].items() if k != "mapping"} == dict(INFO, rows=2)


def test_optional_rawdata_keys_are_not_drift(tmp_path):
    # optional entries name keys of the artifact output (Stat), not mapped column names (Size)
    optional = {"Test.Art": {"Stat"}}
    ok, drift = validate(mapdir(tmp_path), {"Test.Art": {"columns": {"Name": "string", "Mtime": "string"}}}, {"Test.Art": 4}, INFO,
                         optional=optional)
    assert "Test.Art" in ok and drift == []


def test_parameter_dependent_source_is_skipped(tmp_path):
    optional = {"Test.Art": {"*"}}
    ok, drift = validate(mapdir(tmp_path), {"Test.Art": {"columns": {"X": "string"}}}, {"Test.Art": 4}, INFO,
                         optional=optional)
    assert ok == {} and drift == []


def test_load_optional_reads_tsv(tmp_path):
    from ci_validate import load_optional
    f = tmp_path / "optional_fields.tsv"
    f.write_text("source\tcolumns\treason\nTest.Art\tSize, Name\tonly with upload\nOther\t*\tquery dependent\n")
    assert load_optional(str(f)) == {"Test.Art": {"Size", "Name"}, "Other": {"*"}}


def test_optional_by_column_name_does_not_hide_drift(tmp_path):
    optional = {"Test.Art": {"Size"}}
    ok, drift = validate(mapdir(tmp_path), {"Test.Art": {"columns": {"Name": "string", "Mtime": "string"}}}, {"Test.Art": 4}, INFO,
                         optional=optional)
    assert "Test.Art" not in ok and len(drift) == 1


def test_timestamp_and_helper_keys_missing_is_drift(tmp_path):
    # review C1: keys read only by Timestamp or "_" helper columns must be checked too
    text = MAPPING.replace("Timestamp = todatetime(RawData.Mtime)", "Mtime_ = todatetime(RawData.Mtime), Timestamp = Mtime_")
    ok, drift = validate(mapdir(tmp_path, text), {"Test.Art": {"columns": {"Name": "string", "Stat": "object"}}},
                         {"Test.Art": 1}, INFO)
    assert "Test.Art" not in ok and any("Mtime" in d for d in drift)


def test_entries_carry_mapping_fingerprint(tmp_path):
    from ci_validate import fingerprints
    md = mapdir(tmp_path)
    ok, _ = validate(md, {"Test.Art": {"columns": {"Name": "string", "Stat": "object", "Mtime": "string"}}},
                     {"Test.Art": 4}, INFO)
    assert ok["Test.Art"]["mapping"] == fingerprints(md, ["Test.Art"])["Test.Art"]


def test_merge_drops_evidence_when_mapping_changed():
    # review I2: an old entry for a mapping that reads other keys now is no evidence
    old = {"A": dict(INFO, rows=1, mapping="h1"), "B": dict(INFO, rows=1, mapping="h1")}
    merged = merge(old, {}, drifted=set(), current={"A": "h1", "B": "h2"})
    assert "A" in merged and "B" not in merged


def test_merge_keeps_old_entry_when_only_run_changes():
    # review I4: same OS, Velociraptor version and mapping -> keep the first entry (no churn per run)
    old = {"A": dict(INFO, rows=1, run="1", date="2026-12-01", mapping="h")}
    new = {"A": dict(INFO, rows=5, run="2", date="2026-12-20", mapping="h")}
    assert merge(old, new, drifted=set(), current={"A": "h"})["A"]["run"] == "1"
    newer = {"A": dict(INFO, rows=5, run="3", date="2026-12-21", velociraptor="v0.78.0", mapping="h")}
    assert merge(old, newer, drifted=set(), current={"A": "h"})["A"]["run"] == "3"


def test_cli_ignores_local_known_issues_by_default(tmp_path, monkeypatch, capsys):
    # the local (gitignored) tests/known_issues.json must not hide drift: CI does not have it,
    # so a local run would mark sources validated that CI reports as drift
    import ci_validate
    rep = tmp_path / "linux"
    rep.mkdir()
    (rep / "report.json").write_text(json.dumps({"artifacts": [
        {"artifact": "Test.Art", "status": "ok", "sources": {"Test.Art": {"rows": 2}}}]}))
    (rep / "schema.json").write_text(json.dumps({"Test.Art": {"columns": {"Name": "string", "Mtime": "string"}}}))
    monkeypatch.setattr(ci_validate, "load_known_issues", raising=False, value=
                        lambda *a, **k: {"Test.Art": {"Size": {"artifact": "Test.Art", "columns": ["Size"]}}})
    monkeypatch.setattr(sys, "argv", ["ci_validate.py", "--mappings", mapdir(tmp_path), "--report-dir", str(rep),
                                      "--os", "linux", "--run", "1", "--out", str(tmp_path / "v.json")])
    ci_validate.main()
    assert "DRIFT Test.Art" in capsys.readouterr().out
