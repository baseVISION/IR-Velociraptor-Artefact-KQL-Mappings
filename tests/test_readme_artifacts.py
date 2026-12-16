"""Tests for helper_scripts/readme_artifacts.py: artifact status report and README summary."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "helper_scripts"))
from readme_artifacts import platform, render_report, render_summary, replace_summary, status  # noqa: E402

CI = {"Windows.A": {"os": "windows", "run": "7", "date": "2026-12-15", "velociraptor": "v0.77.4", "rows": 3},
      "Linux.B/Src": {"os": "linux", "run": "7", "date": "2026-12-15", "velociraptor": "v0.77.4", "rows": 1}}


def test_status_ci_collection_is_validated():
    level, evidence = status("Windows.A", src={}, lab=set(), ci=CI)
    assert level == "✅" and "CI windows" in evidence and "2026-12-15" in evidence


def test_status_ci_source_counts_for_its_own_line():
    assert status("Linux.B/Src", src={}, lab=set(), ci=CI)[0] == "✅"


def test_status_lab_list_is_validated():
    level, evidence = status("Windows.C", src={}, lab={"Windows.C"}, ci={})
    assert level == "✅" and "lab" in evidence


def test_status_real_fixture_is_validated():
    assert status("Windows.D", src={"Windows.D": ["case anonymised"]}, lab=set(), ci={})[0] == "✅"


def test_status_synthetic_fixture_only():
    level, evidence = status("Windows.E", src={"Windows.E/X": ["synthetic upstream format"]}, lab=set(), ci={})
    assert level == "🧪" and "fixture" in evidence


def test_status_nothing():
    assert status("Windows.F", src={}, lab=set(), ci={})[0] == "⚠️"


def test_platform_of_prefixed_names():
    assert platform("Windows.Sys.Users") == "Windows"
    assert platform("DetectRaptor.Linux.Detection.X") == "Linux"
    assert platform("Exchange.Windows.X") == "Windows"
    assert platform("Generic.Client.Info/Users") == "Generic"


def test_report_groups_by_platform_and_has_table_rows():
    rows = [("Windows.A", "✅", "CI windows"), ("Linux.B", "🧪", "synthetic fixture")]
    md = render_report(rows, "2026-12-16")
    assert "## Linux" in md and "## Windows" in md and md.index("## Linux") < md.index("## Windows")
    assert "| `Windows.A` | ✅ | CI windows |" in md


def test_summary_counts_and_links():
    rows = [("A", "✅", ""), ("B", "✅", ""), ("C", "🧪", ""), ("D", "⚠️", "")]
    s = render_summary(rows)
    assert "4 mapped artifacts" in s and "| ✅ " in s and "| 2 |" in s and "coverage/ARTIFACTS.md" in s


def test_replace_summary_migrates_old_list_and_is_idempotent():
    old = "## Current Parsed Artifacts\n\nIntro line.\n\n- `A`\n- `B` (⚠️ not yet validated against real sample data)\n\n## Next\n"
    new = replace_summary(old, "SUMMARY\n")
    assert "- `A`" not in new and "SUMMARY" in new and "Intro line." in new and "## Next" in new
    assert replace_summary(new, "SUMMARY\n") == new
    assert "OTHER" in replace_summary(new, "OTHER\n") and "SUMMARY" not in replace_summary(new, "OTHER\n")


def test_ci_evidence_of_main_source_does_not_mark_named_source():
    # review I1: "X" validated says nothing about "X/Uploads"
    ci = {"Linux.J": CI["Windows.A"]}
    assert status("Linux.J/Uploads", src={}, lab=set(), ci=ci)[0] == "⚠️"


def test_ci_evidence_of_one_source_does_not_mark_artifact_line():
    ci = {"W.L/ResolvedDomains": CI["Windows.A"]}
    assert status("W.L", src={}, lab=set(), ci=ci)[0] == "⚠️"


def test_fixture_of_main_source_does_not_mark_named_source():
    assert status("W.F/Sub", src={"W.F": ["case anonymised"]}, lab=set(), ci={})[0] == "⚠️"
