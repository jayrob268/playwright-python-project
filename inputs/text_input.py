from __future__ import annotations

from typing import Optional, Union

from playwright.sync_api import expect

from abstract import AbstractInput, JsonData


class TextInput(AbstractInput):
    """A text box, password field or textarea."""

    def set_value(self, value: str) -> None:
        self.locator.fill(value)

    def fill(self, data: Optional[Union[str, JsonData]] = None) -> None:
        """Replace the text by typing it key by key."""
        value = self.resolve(data)
        self.locator.clear()
        self.locator.press_sequentially(value)

    def get_value(self) -> str:
        return self.locator.input_value()

    def verify(self, expected: str) -> None:
        expect(self.locator).to_have_value(expected)

    def get_default_value(self) -> str:
        return self.locator.evaluate("el => el.defaultValue")

    def clear(self) -> None:
        self.locator.clear()
