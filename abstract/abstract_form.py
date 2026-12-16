from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Mapping
from typing import Any, Optional

from faker import Faker
from playwright.sync_api import Locator

from .abstract_input import AbstractInput
from .abstract_page import AbstractPage


class AbstractForm(ABC):
    """Base class for a form: a named set of inputs plus a way to submit them.

    ``faker`` is the Faker the form uses to give its inputs default values: the
    one its page passes in, or else the one shared by all pages
    (``AbstractPage.faker``). Create inputs with ``default=self.faker...``.
    """

    def __init__(self, root: Locator, faker: Optional[Faker] = None) -> None:
        self.root = root
        self.faker: Faker = faker if faker is not None else AbstractPage.faker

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

    def defaults(self) -> dict[str, Any]:
        """The default value of each field that has one."""
        return {name: control.default for name, control in self.fields.items() if control.default is not None}

    def fill(self, data: Optional[Mapping[str, Any]] = None) -> None:
        """Set each named field to the given value.

        With no ``data``, fill every field that has a default with that default.
        """
        for name, value in (self.defaults() if data is None else data).items():
            self.field(name).set_value(value)

    def fill_and_submit(self, data: Optional[Mapping[str, Any]] = None) -> None:
        self.fill(data)
        self.submit()

    def values(self) -> dict[str, Any]:
        return {name: control.get_value() for name, control in self.fields.items()}

    def clear(self) -> None:
        for control in self.fields.values():
            control.clear()
