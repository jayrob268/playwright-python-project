from __future__ import annotations

from collections.abc import Mapping
from typing import Optional

from faker import Faker
from playwright.sync_api import Locator

from abstract import AbstractForm, AbstractInput
from inputs import TextInput


class LoginForm(AbstractForm):
    """The PolicyCenter login form: ``username`` and ``password`` fields.

    No Faker defaults: credentials must come from test data.
    """

    def __init__(self, root: Locator, faker: Optional[Faker] = None) -> None:
        super().__init__(root, faker)
        self.username = TextInput(root.get_by_role("textbox", name="Username"), key="login.username")
        self.password = TextInput(root.get_by_role("textbox", name="Password"), key="login.password")

    @property
    def fields(self) -> Mapping[str, AbstractInput]:
        return {"username": self.username, "password": self.password}

    def submit(self) -> None:
        self.password.locator.press("Enter")
