"""TextFSM template loading and parsing helpers."""

from __future__ import annotations

import importlib.resources as pkg_resources
from typing import Any

import textfsm

from pybdcom.exceptions import BDCOMParseError


def _load_template(name: str) -> str:
    """Load a TextFSM template shipped inside the package."""
    try:
        return (pkg_resources.files("pybdcom.templates") / f"{name}.textfsm").read_text()
    except FileNotFoundError as e:
        raise BDCOMParseError(f"template not found: {name}.textfsm") from e


def parse(template_name: str, text: str) -> list[dict[str, Any]]:
    """Parse CLI `text` with the named TextFSM template.

    Returns a list of dicts (one per record). Empty list if nothing matched.
    """
    import io

    template_src = _load_template(template_name)
    fsm = textfsm.TextFSM(io.StringIO(template_src))
    rows = fsm.ParseText(text)
    return [dict(zip(fsm.header, row)) for row in rows]
