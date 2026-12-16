from __future__ import annotations

from playwright.sync_api import Locator, Page, expect

from abstract import AbstractPage
from forms import LoginForm


class LoginPage(AbstractPage):
    """Page object for the PolicyCenter login screen."""

    path = "/PolicyCenter.do"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.form = LoginForm(page.locator("body"), self.faker)
        self.username: Locator = self.form.username.locator
        self.password: Locator = self.form.password.locator
        # Placeholder: record PolicyCenter's wrong-password message with codegen and use it here.
        self.error: Locator = page.get_by_role("alert")

    def wait_until_loaded(self) -> None:
        expect(self.username).to_be_visible()

    def login(self, username: str, password: str) -> None:
        self.form.fill_and_submit({"username": username, "password": password})
