import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "helper_scripts"))

from coverage_check import check, deferred_markdown  # noqa: E402

HEADER = "status\tartifact\torigin\ttype\tsources\treason\twhat_is_needed\n"
MAPPING = """.create-or-alter function RouteA() {
    RawVelociraptorEvents | where Artifact == "A.Mapped/Src"
}
.alter table TA policy update @'[{"IsEnabled": true, "Source": "RawVelociraptorEvents", "Query": "RouteA()", "IsTransactional": false}]'
"""


def setup(tmp_path, inventory_rows):
    m = tmp_path / "mappings"
    m.mkdir()
    (m / "A.Mapped.kql").write_text(MAPPING)
    inv = tmp_path / "inv.tsv"
    inv.write_text(HEADER + "".join("\t".join(r) + "\n" for r in inventory_rows))
    return str(m), str(inv)


def test_complete_inventory_is_clean(tmp_path):
    m, inv = setup(tmp_path, [("mapped", "A.Mapped", "x", "CLIENT", "1", "", "")])
    assert check(m, inv) == []


def test_todo_reported(tmp_path):
    m, inv = setup(tmp_path, [("mapped", "A.Mapped", "x", "CLIENT", "1", "", ""),
                              ("todo", "B.Open", "x", "CLIENT", "1", "", "")])
    assert any("todo" in e and "B.Open" in e for e in check(m, inv))


def test_mapped_without_route_reported(tmp_path):
    m, inv = setup(tmp_path, [("mapped", "A.Mapped", "x", "CLIENT", "1", "", ""),
                              ("mapped", "C.Gone", "x", "CLIENT", "1", "", "")])
    assert any("C.Gone" in e and "no route" in e for e in check(m, inv))


def test_route_not_in_inventory_reported(tmp_path):
    m, inv = setup(tmp_path, [])
    assert any("A.Mapped" in e and "not in the inventory" in e for e in check(m, inv))


def test_deferred_markdown_lists_reason(tmp_path):
    m, inv = setup(tmp_path, [("deferred", "D.Tool", "x", "CLIENT", "1", "external tool CSV", "a sample")])
    md = deferred_markdown(inv)
    assert "| D.Tool | external tool CSV | a sample |" in md


def test_unrouted_source_reported(tmp_path):
    hdr = HEADER.rstrip("\n") + "\tsource_names\tunrouted_sources\n"
    m = tmp_path / "mappings"
    m.mkdir()
    (m / "A.Mapped.kql").write_text(MAPPING)
    inv = tmp_path / "inv.tsv"
    inv.write_text(hdr + "mapped\tA.Mapped\tx\tCLIENT\t2\t\t\tSrc|Other\t\n")
    assert check(str(m), str(inv)) == ["A.Mapped/Other: source not routed (map it or list it in unrouted_sources)"]
    inv.write_text(hdr + "mapped\tA.Mapped\tx\tCLIENT\t2\t\t\tSrc|Other\tOther=upload only\n")
    assert check(str(m), str(inv)) == []
