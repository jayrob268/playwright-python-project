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
    def get_value(self) -> Any:
        """Read the control's current value."""

    @abstractmethod
    def clear(self) -> None:
        """Reset the control to its empty state."""

    def is_visible(self) -> bool:
        return self.locator.is_visible()

    def is_enabled(self) -> bool:
        return self.locator.is_enabled()
