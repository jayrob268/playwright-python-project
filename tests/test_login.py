import re

import pytest
from playwright.sync_api import Page, expect

from pages import LoginPage, TodoPage


def test_page_title(page: Page) -> None:
    page.goto("/")
    expect(page).to_have_title(re.compile("Demo Todo App"))


def test_successful_login(login_page: LoginPage) -> None:
    login_page.login("demo", "password")

    todo = TodoPage(login_page.page)
    expect(todo.heading).to_be_visible()
    expect(todo.user_name).to_have_text("demo")
    expect(login_page.heading).to_be_hidden()


@pytest.mark.parametrize(
    ("username", "password"),
    [("demo", "wrong"), ("nobody", "password"), ("", "")],
)
def test_invalid_login_shows_error(login_page: LoginPage, username: str, password: str) -> None:
    login_page.login(username, password)

    expect(login_page.error).to_have_text("Invalid username or password")
    expect(login_page.heading).to_be_visible()


def test_logout_returns_to_login(todo_page: TodoPage) -> None:
    todo_page.logout()

    login = LoginPage(todo_page.page)
    expect(login.heading).to_be_visible()
    expect(login.username).to_be_empty()
