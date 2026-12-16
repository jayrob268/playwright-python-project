from __future__ import annotations

from collections.abc import Mapping

from playwright.sync_api import Locator

from abstract import AbstractForm, AbstractInput
from inputs import TextInput


class DemoLoginForm(AbstractForm):
    """The demo app's sign-in form: ``username`` and ``password`` fields."""

    def __init__(self, root: Locator) -> None:
        super().__init__(root)
        self.username = TextInput(root.get_by_label("Username"), key="demo_login.username")
        self.password = TextInput(root.get_by_label("Password"), key="demo_login.password")
        self.submit_button: Locator = root.get_by_role("button", name="Sign in")

    @property
    def fields(self) -> Mapping[str, AbstractInput]:
        return {"username": self.username, "password": self.password}

    def submit(self) -> None:
        self.submit_button.click()
