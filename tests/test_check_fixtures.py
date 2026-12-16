import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "helper_scripts"))

from check_fixtures import check  # noqa: E402

MAPPING = """//ARTIFACT: X.Mapped
.create table XMapped (
    Timestamp: datetime,
    Hostname: string,
    {cols}
    Artifact: string,
    Organization: string,
    ClientId: string,
    FlowId: string,
    IngestionTime: datetime
)

.create-or-alter function RouteXMapped() {{
    RawVelociraptorEvents
    | where Artifact == "X.Mapped"
    | extend
        {extend}
    | project Timestamp, Hostname, {proj}, Artifact, Organization, ClientId, FlowId, IngestionTime
}}

.alter table XMapped policy update @'[{{"IsEnabled": true, "Source": "RawVelociraptorEvents", "Query": "RouteXMapped()", "IsTransactional": {tx}, "PropagateIngestionProperties": false}}]'
"""


def setup(tmp_path, row, artifact="X.Mapped", allow=(), extend="Foo = tostring(RawData.Foo)",
          cols="Foo: string,", proj="Foo", tx="false", name="X.Mapped"):
    tmp_path.mkdir(parents=True, exist_ok=True)
    m = tmp_path / "mappings"
    f = tmp_path / "fixtures"
    m.mkdir()
    f.mkdir()
    (m / f"{name}.kql").write_text(MAPPING.format(cols=cols, extend=extend, proj=proj, tx=tx))
    (f / f"{name}.jsonl").write_text(json.dumps(
        {"_artifact": artifact, "_allow_empty": list(allow), "row": row}) + "\n")
    return str(m), str(f)


def test_unrouted_artifact_reported(tmp_path):
    m, f = setup(tmp_path, {"Foo": "a"}, artifact="X.Y")
    errors = check(m, f, None)
    assert any("no mapping routes X.Y" in e for e in errors)


def test_missing_column_reported(tmp_path):
    m, f = setup(tmp_path, {"Bar": "a"})
    errors = check(m, f, None)
    assert any("Foo" in e and "X.Mapped" in e for e in errors)


def test_allow_empty_suppresses_missing_column(tmp_path):
    m, f = setup(tmp_path, {"Bar": "a"}, allow=["Foo"])
    assert check(m, f, None) == []


def test_reserved_word_reported(tmp_path):
    m, f = setup(tmp_path, {"type": "a"}, extend="type = tostring(RawData.type)",
                 cols="type: string,", proj="type")
    errors = check(m, f, None)
    assert any("reserved" in e for e in errors)


def test_clean_fixture_passes(tmp_path):
    m, f = setup(tmp_path, {"Foo": "a"})
    assert check(m, f, None) == []


def test_transactional_policy_reported(tmp_path):
    m, f = setup(tmp_path, {"Foo": "a"}, tx="true")
    errors = check(m, f, None)
    assert any("IsTransactional" in e for e in errors)




def test_only_filters_fixture_files(tmp_path):
    m, f = setup(tmp_path, {"Foo": "a"}, artifact="X.Y")
    assert check(m, f, "^Nothing") == []





def test_nested_path_checked(tmp_path):
    m, f = setup(tmp_path, {"Cfg": {"TOR": ""}}, extend="TOR = tostring(RawData.Cfg.TOR)",
                 cols="TOR: string,", proj="TOR")
    assert any("Cfg.TOR" in e for e in check(m, f, None))
    m2, f2 = setup(tmp_path / "b", {"Cfg": {"TOR": "x.onion"}}, extend="TOR = tostring(RawData.Cfg.TOR)",
                   cols="TOR: string,", proj="TOR")
    assert check(m2, f2, None) == []


def test_secret_columns_are_allowed(tmp_path):
    # secrets are mapped into typed columns on purpose (decided 2026-12-15)
    m, f = setup(tmp_path, {"NtpwdHash": "x"}, extend="NtpwdHash = tostring(RawData.NtpwdHash)",
                 cols="NtpwdHash: string,", proj="NtpwdHash")
    assert check(m, f, None) == []


def test_helper_columns_not_checked(tmp_path):
    m, f = setup(tmp_path, {"Foo": "a"}, extend="L_ = tostring(RawData.Missing), Foo2 = tostring(RawData.Foo)",
                 cols="Foo2: string,", proj="Foo2")
    assert check(m, f, None) == []

