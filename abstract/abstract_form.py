from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Mapping
from typing import Any

from playwright.sync_api import Locator

from .abstract_input import AbstractInput


class AbstractForm(ABC):
    """Base class for a form: a named set of inputs plus a way to submit them."""

    def __init__(self, root: Locator) -> None:
        self.root = root

    @property
    @abstractmethod
    def fields(self) -> Mapping[str, AbstractInput]:
        """The form's inputs, keyed by field name."""

    @abstractmethod
    def submit(self) -> None:
        """Submit the form, e.g. by clicking its submit button."""

    def field(self, name: str) -> AbstractInput:
        try:
            return self.fields[name]
        except KeyError:
            raise KeyError(f"{type(self).__name__} has no field {name!r}") from None

    def fill(self, data: Mapping[str, Any]) -> None:
        """Set each named field to the given value."""
        for name, value in data.items():
            self.field(name).set_value(value)

    def fill_and_submit(self, data: Mapping[str, Any]) -> None:
        self.fill(data)
        self.submit()

    def values(self) -> dict[str, Any]:
        return {name: control.get_value() for name, control in self.fields.items()}

    def clear(self) -> None:
        for control in self.fields.values():
            control.clear()
