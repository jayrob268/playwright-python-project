from __future__ import annotations

from collections.abc import Mapping

from playwright.sync_api import Locator, Page, expect

from abstract import AbstractForm, AbstractInput, AbstractPage

from inputs import TextInput


class LoginForm(AbstractForm):
    """The sign-in form: ``username`` and ``password`` fields."""

    def __init__(self, root: Locator) -> None:
        super().__init__(root)
        self.username = TextInput(root.get_by_label("Username"), key="login.username")
        self.password = TextInput(root.get_by_label("Password"), key="login.password")
        self.submit_button: Locator = root.get_by_role("button", name="Sign in")

    @property
    def fields(self) -> Mapping[str, AbstractInput]:
        return {"username": self.username, "password": self.password}

    def submit(self) -> None:
        self.submit_button.click()


class LoginPage(AbstractPage):
    """Page object for the sign-in screen."""

    path = "/"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.heading: Locator = page.get_by_role("heading", name="Sign in")
        self.form = LoginForm(page.locator("#login-form"))
        self.username: Locator = self.form.username.locator
        self.password: Locator = self.form.password.locator
        self.error: Locator = page.get_by_role("alert")

    def wait_until_loaded(self) -> None:
        expect(self.heading).to_be_visible()

    def login(self, username: str, password: str) -> None:
        self.form.fill_and_submit({"username": username, "password": password})
