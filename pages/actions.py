from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from playwright.sync_api import Locator, Page, expect

from abstract import AbstractAction

from .demo_login_page import DemoLoginPage
from .login_page import LoginPage
from .new_account_page import NewAccountPage
from .todo_page import TodoPage


def account_tab(page: Page) -> Locator:
    """PolicyCenter's Account tab, which only appears once you are logged in."""
    return page.locator("#TabBar-AccountTab")


def my_summary(page: Page) -> Locator:
    """The "My Summary" heading PolicyCenter shows straight after logging in."""
    return page.get_by_role("heading", name="My Summary")


class LoginAction(AbstractAction):
    """Log in to PolicyCenter and check that the "My Summary" screen appears."""

    def __init__(self, page: Page, username: str, password: str) -> None:
        super().__init__(page)
        self.username = username
        self.password = password

    def perform(self) -> None:
        LoginPage(self.page).login(self.username, self.password)

    def verify(self) -> None:
        expect(my_summary(self.page)).to_be_visible()


class OpenNewAccountAction(AbstractAction):
    """Open Account > New Account and check that "Enter Account Information" appears."""

    def perform(self) -> NewAccountPage:
        account_tab(self.page).locator(".gw-action--expand-button > .gw-icon").click()
        self.page.get_by_role("menuitem", name="New Account").click()
        return NewAccountPage(self.page)

    def verify(self) -> None:
        NewAccountPage(self.page).wait_until_loaded()


class CreatePersonAccountAction(AbstractAction):
    """From "Enter Account Information", create a person account and click Update.

    ``details`` holds the person form's fields, e.g. the ``"account"`` section of
    data.json. The check is that PolicyCenter leaves the "Enter Account
    Information" screen, which it does not do while the form has errors.
    """

    def __init__(self, page: Page, details: Mapping[str, Any]) -> None:
        super().__init__(page)
        self.details = details

    def perform(self) -> None:
        form = NewAccountPage(self.page).start_person_account()
        form.fill(self.details)
        form.submit()

    def verify(self) -> None:
        expect(NewAccountPage(self.page).heading).to_be_hidden()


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
