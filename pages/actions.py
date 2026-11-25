from __future__ import annotations

from playwright.sync_api import Page, expect

from abstract import AbstractAction

from .login_page import LoginPage
from .todo_page import TodoPage


class LoginAction(AbstractAction):
    """Sign in from the login screen and check that the todo screen appears."""

    def __init__(self, page: Page, username: str = "demo", password: str = "password") -> None:
        super().__init__(page)
        self.username = username
        self.password = password

    def perform(self) -> TodoPage:
        LoginPage(self.page).login(self.username, self.password)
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
