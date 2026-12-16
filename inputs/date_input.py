from __future__ import annotations

from datetime import date
from typing import Optional, Union

from playwright.sync_api import expect

from abstract import AbstractInput, JsonData

DateValue = Union[date, str]


def _iso(value: DateValue) -> str:
    """Normalise a ``date`` or ``YYYY-MM-DD`` string; raises ``ValueError`` otherwise."""
    return value.isoformat() if isinstance(value, date) else date.fromisoformat(value).isoformat()


class DateInput(AbstractInput):
    """An ``<input type="date">``. Accepts a ``date`` or an ISO ``YYYY-MM-DD`` string."""

    def set_value(self, value: DateValue) -> None:
        self.locator.fill(_iso(value))

    def fill(self, data: Optional[Union[DateValue, JsonData]] = None) -> None:
        """Set the date. Browsers draw their own date pickers, so this sets the value directly.

        In JSON data, write the date as a ``"YYYY-MM-DD"`` string.
        """
        self.set_value(self.resolve(data))

    def get_value(self) -> Optional[date]:
        return self._parse(self.locator.input_value())

    def verify(self, expected: Optional[DateValue]) -> None:
        expect(self.locator).to_have_value("" if expected is None else _iso(expected))

    def get_default_value(self) -> Optional[date]:
        return self._parse(self.locator.evaluate("el => el.defaultValue"))

    def clear(self) -> None:
        self.locator.fill("")

    @staticmethod
    def _parse(text: str) -> Optional[date]:
        return date.fromisoformat(text) if text else None
