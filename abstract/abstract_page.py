from __future__ import annotations

import os
from abc import ABC, abstractmethod
from typing import ClassVar

from faker import Faker
from playwright.sync_api import Page

DEFAULT_FAKER_LOCALE = "en_IE"


def make_faker() -> Faker:
    """A Faker set up from the environment.

    ``FAKER_LOCALE`` picks the locale (default ``en_IE``), which shapes names,
    addresses and phone numbers. ``FAKER_SEED`` makes every run generate the same
    values, which helps when re-running a failure.
    """
    faker = Faker(os.environ.get("FAKER_LOCALE", DEFAULT_FAKER_LOCALE))
    seed = os.environ.get("FAKER_SEED")
    if seed:
        faker.seed_instance(int(seed))
    return faker


class AbstractPage(ABC):
    """Base class for a page object: one screen or route of the app under test.

    ``faker`` is one Faker instance shared by every page object. Pages hand it to
    their forms, which use it to give their inputs default values.
    """

    faker: ClassVar[Faker] = make_faker()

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
