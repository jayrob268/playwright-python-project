"""Tests for the forms, inputs and actions built on the abstract base classes."""

import pytest
from playwright.sync_api import Page, expect

from pages import AddTodosAction, LoginAction, LoginPage, TodoPage


def test_login_page_open_waits_for_load(page: Page) -> None:
    login = LoginPage(page).open()

    expect(login.heading).to_be_visible()
    assert login.title == "Demo Todo App"


def test_login_form_fill_values_and_clear(login_page: LoginPage) -> None:
    form = login_page.form
    form.fill({"username": "demo", "password": "secret"})

    assert form.values() == {"username": "demo", "password": "secret"}

    form.clear()
    assert form.values() == {"username": "", "password": ""}


def test_form_rejects_unknown_field(login_page: LoginPage) -> None:
    with pytest.raises(KeyError, match="LoginForm has no field 'email'"):
        login_page.form.fill({"email": "demo@example.com"})


def test_login_action_returns_todo_page(login_page: LoginPage) -> None:
    todo = LoginAction(login_page.page)()

    assert isinstance(todo, TodoPage)
    expect(todo.heading).to_be_visible()


def test_login_action_verify_fails_on_bad_credentials(login_page: LoginPage) -> None:
    with pytest.raises(AssertionError):
        LoginAction(login_page.page, password="wrong").execute()


def test_add_todos_action(todo_page: TodoPage) -> None:
    AddTodosAction(todo_page.page, "Buy milk", "Write tests").execute()

    expect(todo_page.count).to_have_text("2 items left")


def test_checkbox_input(todo_page: TodoPage) -> None:
    todo_page.add("Buy milk")
    box = todo_page.checkbox("Buy milk")

    box.set_value(True)
    assert box.get_value() is True

    box.clear()
    assert box.get_value() is False
