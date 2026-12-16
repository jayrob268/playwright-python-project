from __future__ import annotations

import re
from typing import List, Optional, Union

from playwright.sync_api import Locator, expect

from abstract import AbstractInput, JsonData


class AutocompleteInput(AbstractInput):
    """A text box that shows a list of suggestions as you type.

    ``locator`` is the text box. ``suggestions`` locates the suggestion items; by
    default, any element with ``role="option"`` on the page.
    """

    def __init__(
        self,
        locator: Locator,
        suggestions: Optional[Locator] = None,
        key: Optional[str] = None,
        default: Optional[str] = None,
    ) -> None:
        super().__init__(locator, key, default)
        self.suggestions = suggestions if suggestions is not None else locator.page.get_by_role("option")

    def type_query(self, query: str) -> None:
        """Type ``query`` key by key, the way a user would, so suggestions update."""
        self.locator.fill("")
        self.locator.press_sequentially(query)

    def suggestion_texts(self) -> List[str]:
        return [text.strip() for text in self.suggestions.all_inner_texts()]

    def set_value(self, value: str, query: Optional[str] = None) -> None:
        """Type ``query`` (default: all of ``value``) and pick the suggestion matching ``value``."""
        self.fill(value, query)  # a plain value: resolve() passes it through

    def fill(self, data: Optional[Union[str, JsonData]] = None, query: Optional[str] = None) -> None:
        """Type ``query`` (default: all of the value) and pick the suggestion matching the value."""
        value = self.resolve(data)
        self.type_query(query if query is not None else value)
        self.suggestions.filter(has_text=re.compile(rf"^\s*{re.escape(value)}\s*$")).first.click()

    def get_value(self) -> str:
        return self.locator.input_value()

    def verify(self, expected: str) -> None:
        expect(self.locator).to_have_value(expected)

    def get_default_value(self) -> str:
        return self.locator.evaluate("el => el.defaultValue")

    def clear(self) -> None:
        self.locator.clear()
