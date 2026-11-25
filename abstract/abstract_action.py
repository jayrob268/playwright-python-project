from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from playwright.sync_api import Page


class AbstractAction(ABC):
    """Base class for a reusable user action (e.g. "log in", "add a todo").

    Subclasses implement ``perform``; ``verify`` is an optional hook to check the
    outcome. Call ``execute()`` (or the instance itself) to run both.
    """

    def __init__(self, page: Page) -> None:
        self.page = page

    @abstractmethod
    def perform(self) -> Any:
        """Carry out the action in the browser."""

    def verify(self) -> None:
        """Check that the action had the intended effect. Does nothing by default."""

    def execute(self) -> Any:
        result = self.perform()
        self.verify()
        return result

    def __call__(self) -> Any:
        return self.execute()
