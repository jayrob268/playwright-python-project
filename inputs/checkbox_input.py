from __future__ import annotations

from typing import Optional, Union

from playwright.sync_api import expect

from abstract import AbstractInput, JsonData


class CheckboxInput(AbstractInput):
    """A checkbox; its value is ``True`` when checked."""

    def set_value(self, value: bool) -> None:
        self.locator.set_checked(value)

    def fill(self, data: Optional[Union[bool, JsonData]] = None) -> None:
        """Click the checkbox if it is not already in the wanted state."""
        value = self.resolve(data)
        if self.get_value() != value:
            self.locator.click()

    def get_value(self) -> bool:
        return self.locator.is_checked()

    def verify(self, expected: bool) -> None:
        expect(self.locator).to_be_checked(checked=expected)

    def get_default_value(self) -> bool:
        return self.locator.evaluate("el => el.defaultChecked")

    def clear(self) -> None:
        self.locator.uncheck()
