from __future__ import annotations

from playwright.sync_api import Locator, Page, expect

from abstract import AbstractPage
from forms import DemoLoginForm


class DemoLoginPage(AbstractPage):
    """Page object for the demo app's sign-in screen."""

    path = "/"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.heading: Locator = page.get_by_role("heading", name="Sign in")
        self.form = DemoLoginForm(page.locator("#login-form"), self.faker)
        self.username: Locator = self.form.username.locator
        self.password: Locator = self.form.password.locator
        self.error: Locator = page.get_by_role("alert")

    def wait_until_loaded(self) -> None:
        expect(self.heading).to_be_visible()

    def login(self, username: str, password: str) -> None:
        self.form.fill_and_submit({"username": username, "password": password})
