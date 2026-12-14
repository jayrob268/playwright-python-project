"""Step definitions for features/demo_login.feature."""

from playwright.sync_api import Page, expect
from pytest_bdd import scenarios, then, when

from pages import DemoLoginPage, TodoPage
from tests.support import step_text

scenarios("demo_login.feature")


@when(step_text('I sign in as "{username:q}" with password "{password:q}"'))
def sign_in(login_page: DemoLoginPage, username: str, password: str) -> None:
    login_page.login(username, password)


@when("I sign out")
def sign_out(todo_page: TodoPage) -> None:
    todo_page.logout()


@then(step_text('I should be greeted as "{name:q}"'))
def greeted_as(page: Page, name: str) -> None:
    expect(TodoPage(page).user_name).to_have_text(name)


@then("the sign-in form should be hidden")
def sign_in_hidden(page: Page) -> None:
    expect(DemoLoginPage(page).heading).to_be_hidden()


@then(step_text('I should see the error "{message:q}"'))
def see_error(page: Page, message: str) -> None:
    expect(DemoLoginPage(page).error).to_have_text(message)


@then("I should be on the sign-in page")
@then("I should still be on the sign-in page")
def on_sign_in_page(page: Page) -> None:
    expect(DemoLoginPage(page).heading).to_be_visible()


@then("the username field should be empty")
def username_empty(page: Page) -> None:
    expect(DemoLoginPage(page).username).to_be_empty()
