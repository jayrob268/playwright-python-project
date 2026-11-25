from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from playwright.sync_api import Locator


class AbstractInput(ABC):
    """Base class for a single form control (text box, checkbox, select, ...)."""

    def __init__(self, locator: Locator) -> None:
        self.locator = locator

    @abstractmethod
    def set_value(self, value: Any) -> None:
        """Put a value into the control (type text, check a box, choose an option, ...)."""

    @abstractmethod
    def fill(self, value: Any) -> None:
        """Enter a value the way a user would (e.g. key by key for text).

        Use this when the page reacts to individual user events; ``set_value`` may
        take a faster shortcut.
        """

    @abstractmethod
    def get_value(self) -> Any:
        """Read the control's current value."""

    @abstractmethod
    def verify(self, expected: Any) -> None:
        """Assert that the control currently holds ``expected``.

        Retries until Playwright's expect timeout, then raises ``AssertionError``.
        """

    @abstractmethod
    def get_default_value(self) -> Any:
        """The value the control has when the page loads (its HTML default).

        This does not change when the user edits the control, so it is what the
        control returns to when its form is reset.
        """

    @abstractmethod
    def clear(self) -> None:
        """Reset the control to its empty state."""

    def is_visible(self) -> bool:
        return self.locator.is_visible()

    def is_enabled(self) -> bool:
        return self.locator.is_enabled()
