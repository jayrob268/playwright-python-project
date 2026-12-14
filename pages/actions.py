from __future__ import annotations

from playwright.sync_api import Locator, Page, expect

from abstract import AbstractAction

from .demo_login_page import DemoLoginPage
from .login_page import LoginPage
from .todo_page import TodoPage


def account_tab(page: Page) -> Locator:
    """PolicyCenter's Account tab, which only appears once you are logged in."""
    return page.locator("#TabBar-AccountTab")


class LoginAction(AbstractAction):
    """Log in to PolicyCenter and check that the Account tab appears."""

    def __init__(self, page: Page, username: str, password: str) -> None:
        super().__init__(page)
        self.username = username
        self.password = password

    def perform(self) -> None:
        LoginPage(self.page).login(self.username, self.password)

    def verify(self) -> None:
        expect(account_tab(self.page)).to_be_visible()


class DemoLoginAction(AbstractAction):
    """Sign in to the demo app and check that the todo screen appears."""

    def __init__(self, page: Page, username: str = "demo", password: str = "password") -> None:
        super().__init__(page)
        self.username = username
        self.password = password

    def perform(self) -> TodoPage:
        DemoLoginPage(self.page).login(self.username, self.password)
        return TodoPage(self.page)

    def verify(self) -> None:
        todo = TodoPage(self.page)
        todo.wait_until_loaded()
        expect(todo.user_name).to_have_text(self.username)


class AddTodosAction(AbstractAction):
    """Add one or more todos and check that each one shows up in the list."""

    def __init__(self, page: Page, *texts: str) -> None:
        super().__init__(page)
        self.texts = texts

    def perform(self) -> TodoPage:
        todo = TodoPage(self.page)
        todo.add(*self.texts)
        return todo

    def verify(self) -> None:
        items = TodoPage(self.page).items
        for text in self.texts:
            expect(items.filter(has_text=text)).to_have_count(1)
