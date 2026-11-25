from playwright.sync_api import Locator, Page


class LoginPage:
    """Page object for the sign-in screen."""

    def __init__(self, page: Page) -> None:
        self.page = page
        self.heading: Locator = page.get_by_role("heading", name="Sign in")
        self.username: Locator = page.get_by_label("Username")
        self.password: Locator = page.get_by_label("Password")
        self.submit: Locator = page.get_by_role("button", name="Sign in")
        self.error: Locator = page.get_by_role("alert")

    def open(self) -> "LoginPage":
        self.page.goto("/")
        return self

    def login(self, username: str, password: str) -> None:
        self.username.fill(username)
        self.password.fill(password)
        self.submit.click()
