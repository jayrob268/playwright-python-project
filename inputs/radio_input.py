from __future__ import annotations

import json
from typing import Optional, Union

from playwright.sync_api import Locator, expect

from abstract import AbstractInput, JsonData


class RadioInput(AbstractInput):
    """A group of radio buttons that share a name.

    ``locator`` is the element that contains the group (a fieldset, a
    ``role="radiogroup"`` element, ...). Values are the radios' ``value`` attributes;
    use ``select_by_label`` to choose by label text instead.
    """

    @property
    def radios(self) -> Locator:
        return self.locator.locator("input[type=radio]")

    def radio(self, value: str) -> Locator:
        return self.locator.locator(f"input[type=radio][value={json.dumps(value)}]")

    def set_value(self, value: str) -> None:
        self.radio(value).check()

    def fill(self, data: Optional[Union[str, JsonData]] = None) -> None:
        """Click the radio button with this value."""
        self.radio(self.resolve(data)).click()

    def select_by_label(self, label: str) -> None:
        self.locator.get_by_role("radio", name=label, exact=True).check()

    def get_value(self) -> Optional[str]:
        checked = self.locator.locator("input[type=radio]:checked")
        return checked.get_attribute("value") if checked.count() else None

    def verify(self, expected: Optional[str]) -> None:
        checked = self.locator.locator("input[type=radio]:checked")
        if expected is None:
            expect(checked).to_have_count(0)
        else:
            expect(checked).to_have_count(1)
            expect(checked).to_have_attribute("value", expected)

    def get_default_value(self) -> Optional[str]:
        return self.radios.evaluate_all(
            "els => { const el = els.find(e => e.defaultChecked); return el ? el.value : null; }"
        )

    def clear(self) -> None:
        # Users cannot uncheck a radio group, so reset it directly.
        self.radios.evaluate_all(
            """els => els.forEach(el => {
                if (el.checked) {
                    el.checked = false;
                    el.dispatchEvent(new Event('change', { bubbles: true }));
                }
            })"""
        )
