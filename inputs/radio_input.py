from __future__ import annotations

import json
from typing import Optional

from abstract import AbstractInput


class RadioInput(AbstractInput):
    """A group of radio buttons that share a name.

    ``locator`` is the element that contains the group (a fieldset, a
    ``role="radiogroup"`` element, ...). Values are the radios' ``value`` attributes;
    use ``select_by_label`` to choose by label text instead.
    """

    @property
    def radios(self):
        return self.locator.locator("input[type=radio]")

    def set_value(self, value: str) -> None:
        self.locator.locator(f"input[type=radio][value={json.dumps(value)}]").check()

    def select_by_label(self, label: str) -> None:
        self.locator.get_by_role("radio", name=label, exact=True).check()

    def get_value(self) -> Optional[str]:
        checked = self.locator.locator("input[type=radio]:checked")
        return checked.get_attribute("value") if checked.count() else None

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
