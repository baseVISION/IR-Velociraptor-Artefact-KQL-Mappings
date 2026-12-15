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
    assert check(m, f, None, legacy_tables={"XMapped"}) == []


def test_secret_column_reported(tmp_path):
    m, f = setup(tmp_path, {"Password": "x"}, extend="Password = tostring(RawData.Password)",
                 cols="Password: string,", proj="Password")
    errors = check(m, f, None)
    assert any("secret" in e and "Password" in e for e in errors)


def test_password_metadata_column_allowed(tmp_path):
    m, f = setup(tmp_path, {"PasswordLastSet": "x"},
                 extend="PasswordLastSet = todatetime(RawData.PasswordLastSet)",
                 cols="PasswordLastSet: datetime,", proj="PasswordLastSet")
    assert check(m, f, None) == []


def test_only_filters_fixture_files(tmp_path):
    m, f = setup(tmp_path, {"Foo": "a"}, artifact="X.Y")
    assert check(m, f, "^Nothing") == []


def test_hash_column_names(tmp_path):
    m, f = setup(tmp_path, {"DocumentHash": "x"}, extend="DocumentHash = tostring(RawData.DocumentHash)",
                 cols="DocumentHash: string,", proj="DocumentHash")
    assert check(m, f, None) == []
    m2, f2 = setup(tmp_path / "b", {"NtpwdHash": "x"}, extend="NtpwdHash = tostring(RawData.NtpwdHash)",
                   cols="NtpwdHash: string,", proj="NtpwdHash")
    assert any("secret" in e for e in check(m2, f2, None))


def test_column_order_of_shipped_table(tmp_path):
    m, f = setup(tmp_path, {"Foo": "a"})
    shipped = {"XMapped": ["Timestamp", "Hostname", "Foo", "Artifact", "Organization", "ClientId",
                           "FlowId", "IngestionTime", "Old"]}
    assert any("column order" in e for e in check(m, f, None, shipped=shipped))
    ok = {"XMapped": ["Timestamp", "Hostname", "Foo", "Artifact", "Organization", "ClientId", "FlowId",
                      "IngestionTime"]}
    assert check(m, f, None, shipped=ok) == []


def test_added_columns_need_create_merge(tmp_path):
    m, f = setup(tmp_path, {"Foo": "a"})
    shipped = {"XMapped": ["Timestamp", "Hostname"]}
    assert any("create-merge" in e for e in check(m, f, None, shipped=shipped))


def test_nested_path_checked(tmp_path):
    m, f = setup(tmp_path, {"Cfg": {"TOR": ""}}, extend="TOR = tostring(RawData.Cfg.TOR)",
                 cols="TOR: string,", proj="TOR")
    assert any("Cfg.TOR" in e for e in check(m, f, None))
    m2, f2 = setup(tmp_path / "b", {"Cfg": {"TOR": "x.onion"}}, extend="TOR = tostring(RawData.Cfg.TOR)",
                   cols="TOR: string,", proj="TOR")
    assert check(m2, f2, None) == []
