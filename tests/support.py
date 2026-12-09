"""Helpers shared by the step definition modules."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Callable, Optional

import parse
from pytest_bdd import parsers

PROJECT_ROOT = Path(__file__).resolve().parent.parent
"""The repository root, where data.json lives."""


@parse.with_pattern(r'[^"]*')
def _quoted(text: str) -> str:
    return text


def step_text(fmt: str) -> parsers.parse:
    """A ``parse`` step pattern that also understands ``{name:q}``.

    ``{name:q}`` matches the text between double quotes, including an empty
    string, which plain ``{name}`` does not.
    """
    return parsers.parse(fmt, extra_types={"q": _quoted})


def capture(func: Callable[..., Any], *args: Any, **kwargs: Any) -> Optional[Exception]:
    """Call ``func`` and return the exception it raised, or ``None``."""
    try:
        func(*args, **kwargs)
    except Exception as exc:  # noqa: BLE001 - the scenario checks the type
        return exc
    return None


def column(datatable: list[list[str]]) -> list[str]:
    """The first cell of each row of a one-column data table."""
    return [row[0] for row in datatable]
