from __future__ import annotations

from abc import ABC, abstractmethod

from playwright.sync_api import Page


class AbstractPage(ABC):
    """Base class for a page object: one screen or route of the app under test."""

    def __init__(self, page: Page) -> None:
        self.page = page

    @property
    @abstractmethod
    def path(self) -> str:
        """URL path of this page, relative to the configured base URL (e.g. "/login")."""

    @abstractmethod
    def wait_until_loaded(self) -> None:
        """Block until the page is ready to use, e.g. by expecting a key element to be visible."""

    def open(self) -> AbstractPage:
        """Navigate to this page and wait until it has loaded."""
        self.page.goto(self.path)
        self.wait_until_loaded()
        return self

    @property
    def title(self) -> str:
        return self.page.title()

    @property
    def url(self) -> str:
        return self.page.url
