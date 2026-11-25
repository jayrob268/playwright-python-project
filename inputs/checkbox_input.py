from __future__ import annotations

from abstract import AbstractInput


class CheckboxInput(AbstractInput):
    """A checkbox; its value is ``True`` when checked."""

    def set_value(self, value: bool) -> None:
        self.locator.set_checked(value)

    def get_value(self) -> bool:
        return self.locator.is_checked()

    def clear(self) -> None:
        self.locator.uncheck()
