from __future__ import annotations

from typing import List, Optional, Union

from playwright.sync_api import expect

from abstract import AbstractInput, JsonData

SelectValue = Union[str, List[str]]


class SelectInput(AbstractInput):
    """A native ``<select>`` element, single or ``multiple``.

    Values are option ``value`` attributes. For a multi-select, pass and get a list.
    Use ``select_by_label`` to choose by visible text instead.
    """

    def set_value(self, value: SelectValue) -> None:
        self.locator.select_option(value=value)

    def fill(self, data: Optional[Union[SelectValue, JsonData]] = None) -> None:
        """Choose the option(s), as a user picking from the list would.

        In JSON data, give a multi-select a list of values.
        """
        self.set_value(self.resolve(data))

    def select_by_label(self, label: SelectValue) -> None:
        self.locator.select_option(label=label)

    def is_multiple(self) -> bool:
        return self.locator.evaluate("el => el.multiple")

    def get_value(self) -> Optional[SelectValue]:
        return self.locator.evaluate(
            """el => el.multiple
                ? Array.from(el.selectedOptions, o => o.value)
                : (el.selectedIndex === -1 ? null : el.value)"""
        )

    def verify(self, expected: Optional[SelectValue]) -> None:
        if isinstance(expected, list):
            expect(self.locator).to_have_values(expected)
        elif expected is None:
            expect(self.locator.locator("option:checked")).to_have_count(0)
        else:
            expect(self.locator).to_have_value(expected)

    def get_default_value(self) -> Optional[SelectValue]:
        """Option(s) marked ``selected`` in the HTML.

        With none marked, a single select starts on its first option.
        """
        return self.locator.evaluate(
            """el => {
                const picked = Array.from(el.options).filter(o => o.defaultSelected).map(o => o.value);
                if (el.multiple) return picked;
                if (picked.length) return picked[picked.length - 1];
                return el.options.length ? el.options[0].value : null;
            }"""
        )

    def get_label(self) -> Optional[SelectValue]:
        """Visible text of the selected option(s)."""
        return self.locator.evaluate(
            """el => el.multiple
                ? Array.from(el.selectedOptions, o => o.label)
                : (el.selectedIndex === -1 ? null : el.selectedOptions[0].label)"""
        )

    def options(self) -> List[str]:
        """``value`` of every option, in order."""
        return self.locator.evaluate("el => Array.from(el.options, o => o.value)")

    def clear(self) -> None:
        """Deselect everything: ``get_value()`` is then ``None`` (single) or ``[]`` (multiple)."""
        self.locator.select_option([])
