from __future__ import annotations

from collections.abc import Mapping

from playwright.sync_api import Locator, Page, expect

from abstract import AbstractForm, AbstractInput, AbstractPage
from inputs import TextInput


class LoginForm(AbstractForm):
    """The PolicyCenter login form: ``username`` and ``password`` fields."""

    def __init__(self, root: Locator) -> None:
        super().__init__(root)
        self.username = TextInput(root.get_by_role("textbox", name="Username"), key="login.username")
        self.password = TextInput(root.get_by_role("textbox", name="Password"), key="login.password")

    @property
    def fields(self) -> Mapping[str, AbstractInput]:
        return {"username": self.username, "password": self.password}

    def submit(self) -> None:
        self.password.locator.press("Enter")


class LoginPage(AbstractPage):
    """Page object for the PolicyCenter login screen."""

    path = "/PolicyCenter.do"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.form = LoginForm(page.locator("body"))
        self.username: Locator = self.form.username.locator
        self.password: Locator = self.form.password.locator
        # Placeholder: record PolicyCenter's wrong-password message with codegen and use it here.
        self.error: Locator = page.get_by_role("alert")

    def wait_until_loaded(self) -> None:
        expect(self.username).to_be_visible()

    def login(self, username: str, password: str) -> None:
        self.form.fill_and_submit({"username": username, "password": password})
