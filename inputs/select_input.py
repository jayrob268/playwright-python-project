from __future__ import annotations

from typing import List, Optional, Union

from abstract import AbstractInput

SelectValue = Union[str, List[str]]


class SelectInput(AbstractInput):
    """A native ``<select>`` element, single or ``multiple``.

    Values are option ``value`` attributes. For a multi-select, pass and get a list.
    Use ``select_by_label`` to choose by visible text instead.
    """

    def set_value(self, value: SelectValue) -> None:
        self.locator.select_option(value=value)

    def select_by_label(self, label: SelectValue) -> None:
        self.locator.select_option(label=label)

    def get_value(self) -> Optional[SelectValue]:
        return self.locator.evaluate(
            """el => el.multiple
                ? Array.from(el.selectedOptions, o => o.value)
                : (el.selectedIndex === -1 ? null : el.value)"""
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
