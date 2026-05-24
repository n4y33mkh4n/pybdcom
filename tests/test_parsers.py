"""Tests for the bundled TextFSM templates."""

from __future__ import annotations

from pathlib import Path

import pytest

from pybdcom.parsers import parse


FIXTURES = Path(__file__).parent / "fixtures"


def _read(name: str) -> str:
    return (FIXTURES / name).read_text()


def test_show_version_parses() -> None:
    rows = parse("bdcom_show_version", _read("show_version.txt"))
    assert rows, "expected at least one record from show version"
    r = rows[0]
    assert r["VERSION"] == "2.9.0B"
    assert r["MODEL"] == "S2928C"
    assert r["SERIAL"] == "BD2928C12345"
    assert "weeks" in r["UPTIME"]


def test_show_interface_brief_parses() -> None:
    rows = parse("bdcom_show_interface_brief", _read("show_interface_brief.txt"))
    assert len(rows) >= 4, f"expected several interfaces, got {len(rows)}"
    names = {r["INTERFACE"] for r in rows}
    assert "GigaEthernet0/1" in names
    assert "VLAN1" in names


def test_show_vlan_parses() -> None:
    rows = parse("bdcom_show_vlan", _read("show_vlan.txt"))
    assert any(r.get("VLAN_ID") == "1" for r in rows)
    assert any(r.get("NAME") == "customer-residential" for r in rows)


@pytest.mark.parametrize(
    "template,fixture",
    [
        ("bdcom_show_version",         "show_version.txt"),
        ("bdcom_show_interface_brief", "show_interface_brief.txt"),
        ("bdcom_show_vlan",            "show_vlan.txt"),
    ],
)
def test_template_never_explodes_on_fixture(template: str, fixture: str) -> None:
    # Sanity: parser should not raise on its own fixture.
    parse(template, _read(fixture))
