from __future__ import annotations

import json
import os
from abc import ABC, abstractmethod
from collections.abc import Mapping
from pathlib import Path
from typing import Any, Optional, Union

from playwright.sync_api import Locator

JsonPath = Union[str, "os.PathLike[str]"]
"""A path to a JSON file: any ``os.PathLike``, or a ``str`` ending in ``.json``."""

JsonData = Union[Mapping, JsonPath]
"""JSON test data: a dict loaded from JSON, or the path of a JSON file."""


def load_json(path: JsonPath) -> Any:
    """Read and parse a JSON file."""
    with open(path, encoding="utf-8") as file:
        return json.load(file)


def is_json_path(data: Any) -> bool:
    return isinstance(data, os.PathLike) or (isinstance(data, str) and data.lower().endswith(".json"))


class AbstractInput(ABC):
    """Base class for a single form control (text box, checkbox, select, ...).

    ``key`` names this control's entry in JSON test data, so ``fill`` can take the
    whole data set and pick out its own value. Use dots to reach into nested
    objects: ``"profile.country"`` reads ``data["profile"]["country"]``.
    """

    def __init__(self, locator: Locator, key: Optional[str] = None) -> None:
        self.locator = locator
        self.key = key

    def resolve(self, data: Any) -> Any:
        """Turn the argument given to ``fill`` into the value to enter.

        - a ``Mapping`` (e.g. the result of ``json.load``) gives the value under ``key``
        - an ``os.PathLike``, or a ``str`` ending in ``.json``, is read as a JSON file
          and then looked up the same way
        - anything else is already the value and is returned unchanged
        """
        if is_json_path(data):
            data = load_json(data)
        elif not isinstance(data, Mapping):
            return data
        return self._lookup(data)

    def _lookup(self, data: Mapping) -> Any:
        name = type(self).__name__
        if not self.key:
            raise ValueError(f"{name} has no key, so it cannot pick its value out of JSON data")
        value: Any = data
        for part in self.key.split("."):
            if not isinstance(value, Mapping) or part not in value:
                raise KeyError(f"{name} found no value for {self.key!r} in the JSON data")
            value = value[part]
        return value

    @abstractmethod
    def set_value(self, value: Any) -> None:
        """Put a value into the control (type text, check a box, choose an option, ...)."""

    @abstractmethod
    def fill(self, data: Any) -> None:
        """Enter a value the way a user would (e.g. key by key for text).

        ``data`` is either the value itself or JSON test data (a dict, or the path of a
        ``.json`` file) holding the value under this input's ``key``. Implementations
        start with ``value = self.resolve(data)``.

        Use this when the page reacts to individual user events; ``set_value`` may
        take a faster shortcut.
        """

    @abstractmethod
    def get_value(self) -> Any:
        """Read the control's current value."""

    @abstractmethod
    def verify(self, expected: Any) -> None:
        """Assert that the control currently holds ``expected``.

        Retries until Playwright's expect timeout, then raises ``AssertionError``.
        """

    @abstractmethod
    def get_default_value(self) -> Any:
        """The value the control has when the page loads (its HTML default).

        This does not change when the user edits the control, so it is what the
        control returns to when its form is reset.
        """

    @abstractmethod
    def clear(self) -> None:
        """Reset the control to its empty state."""

    def is_visible(self) -> bool:
        return self.locator.is_visible()

    def is_enabled(self) -> bool:
        return self.locator.is_enabled()
