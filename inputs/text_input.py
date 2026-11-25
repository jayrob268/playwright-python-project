from __future__ import annotations

from abstract import AbstractInput


class TextInput(AbstractInput):
    """A text box, password field or textarea."""

    def set_value(self, value: str) -> None:
        self.locator.fill(value)

    def get_value(self) -> str:
        return self.locator.input_value()

    def clear(self) -> None:
        self.locator.clear()
