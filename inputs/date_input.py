from __future__ import annotations

from datetime import date
from typing import Optional, Union

from abstract import AbstractInput


class DateInput(AbstractInput):
    """An ``<input type="date">``. Accepts a ``date`` or an ISO ``YYYY-MM-DD`` string."""

    def set_value(self, value: Union[date, str]) -> None:
        text = value.isoformat() if isinstance(value, date) else date.fromisoformat(value).isoformat()
        self.locator.fill(text)

    def get_value(self) -> Optional[date]:
        text = self.locator.input_value()
        return date.fromisoformat(text) if text else None

    def clear(self) -> None:
        self.locator.fill("")
