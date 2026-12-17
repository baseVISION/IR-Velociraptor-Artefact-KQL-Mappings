import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "helper_scripts"))

from registry_hunter_rules import check, kql_sources, load_rules, uses  # noqa: E402

RULES = [
    ("Program Execution", "UserAssist"),
    ("Program Execution", "Background Activity Moderator (BAM)"),
    ("User Activity", "RecentDocs: Files recently opened from Windows Explorer"),
    ("ASEP", "Run"),
]


def test_repo_rule_names_exist_upstream():
    """Every rule name / category the Registry Hunter KQL selects exists in coverage/registry_hunter_rules.tsv."""
    assert check() == []


def test_repo_kql_has_rule_selections():
    found = [u for text in kql_sources().values() for u in uses(text)]
    assert len(found) > 20
    assert len(load_rules()) > 100


def test_exact_prefix_key_category_ok():
    kql = '''| where Rule in ("UserAssist", "Run")
    | extend t = case(Rule startswith "Background Activity", "Bam", "")
    | where RuleKey_ == "RecentDocs" or Category in ("ASEP", "User Activity")'''
    assert check(RULES, {"x.kql": kql}) == []


def test_renamed_rule_reported():
    errs = check(RULES, {"x.kql": '| where Rule == "UserAssist (renamed)"'})
    assert len(errs) == 1 and "UserAssist (renamed)" in errs[0]


def test_missing_prefix_key_and_category_reported():
    kql = '''| where Rule startswith "DAM" or RuleKey_ in ("RecentDocs", "TypedPaths") or Category == "Gone"'''
    errs = check(RULES, {"x.kql": kql})
    assert len(errs) == 3


def test_rule_key_is_not_a_full_name():
    # RuleKey_ compares the part before ":", Rule needs the full name
    assert check(RULES, {"x.kql": '| where Rule == "RecentDocs"'}) != []
