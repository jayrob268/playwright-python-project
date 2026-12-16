"""Step definitions for features/page_objects.feature."""

from typing import Any, Dict, Optional

import pytest
from playwright.sync_api import Page, expect
from pytest_bdd import scenarios, then, when

from abstract import AbstractPage
from inputs import CheckboxInput
from pages import AddTodosAction, DemoLoginAction, DemoLoginPage, TodoPage
from tests.support import PROJECT_ROOT, capture, column, step_text

scenarios("page_objects.feature")

CHECKBOX_STATES = {"checked": True, "unchecked": False}


@pytest.fixture
def action() -> Dict[str, Any]:
    """Holds what the last action step returned, under ``"result"``."""
    return {}


@when("I open the sign-in page object", target_fixture="login_page")
def open_sign_in(page: Page) -> DemoLoginPage:
    return DemoLoginPage(page).open()


@when("I fill the sign-in form with:")
def fill_sign_in_form(login_page: DemoLoginPage, datatable) -> None:
    login_page.form.fill(dict(datatable))


@when(step_text('I fill the sign-in inputs from "{filename:q}"'))
def fill_sign_in_inputs_from_json(login_page: DemoLoginPage, filename: str) -> None:
    for control in login_page.form.fields.values():
        control.fill(PROJECT_ROOT / filename)


@when("I submit the sign-in form")
def submit_sign_in_form(login_page: DemoLoginPage) -> None:
    login_page.form.submit()


@when("I clear the sign-in form")
def clear_sign_in_form(login_page: DemoLoginPage) -> None:
    login_page.form.clear()


@when(step_text('I try to fill the sign-in form field "{field:q}" with "{value:q}"'), target_fixture="error")
def try_fill_field(login_page: DemoLoginPage, field: str, value: str) -> Optional[Exception]:
    return capture(login_page.form.fill, {field: value})


@when(
    step_text('I run the login action as "{username:q}" with password "{password:q}"'),
    target_fixture="error",
)
def run_login_action(action: Dict[str, Any], page: Page, username: str, password: str) -> Optional[Exception]:
    try:
        action["result"] = DemoLoginAction(page, username, password).execute()
    except AssertionError as exc:
        return exc
    return None


@when("I run the add-todos action with:")
def run_add_todos_action(todo_page: TodoPage, datatable) -> None:
    AddTodosAction(todo_page.page, *column(datatable)).execute()


@when(step_text('I set the "{text:q}" checkbox to {state:w}'))
def set_checkbox(todo_page: TodoPage, text: str, state: str) -> None:
    todo_page.checkbox(text).set_value(CHECKBOX_STATES[state])


@when(step_text('I clear the "{text:q}" checkbox'))
def clear_checkbox(todo_page: TodoPage, text: str) -> None:
    todo_page.checkbox(text).clear()


@then("the todo page and its form should share the page objects' Faker")
def shared_faker(todo_page: TodoPage) -> None:
    assert todo_page.faker is AbstractPage.faker
    assert todo_page.form.faker is AbstractPage.faker
    assert todo_page.form.text.default


@then("the sign-in heading should be visible")
def sign_in_heading_visible(login_page: DemoLoginPage) -> None:
    expect(login_page.heading).to_be_visible()


@then("the sign-in form should hold:")
def sign_in_form_holds(login_page: DemoLoginPage, datatable) -> None:
    assert login_page.form.values() == dict(datatable)


@then("the action should return the todo page")
def action_returned_todo_page(action: Dict[str, Any]) -> None:
    assert isinstance(action.get("result"), TodoPage)


@then(step_text('the "{text:q}" checkbox should be {state:w}'))
def checkbox_is(todo_page: TodoPage, text: str, state: str) -> None:
    box: CheckboxInput = todo_page.checkbox(text)
    box.verify(CHECKBOX_STATES[state])
    assert box.get_value() is CHECKBOX_STATES[state]
