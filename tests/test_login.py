"""Step definitions for features/login.feature (PolicyCenter)."""

from playwright.sync_api import Page, expect
from pytest_bdd import given, scenarios, then, when

from pages import LoginAction, LoginPage, account_tab
from abstract import load_json
from tests.support import PROJECT_ROOT, step_text

scenarios("login.feature")


@given("I am on the PolicyCenter login page", target_fixture="pc_login_page")
def on_login_page(page: Page) -> LoginPage:
    return LoginPage(page).open()


@when(step_text('I log in with the credentials from "{filename:q}"'))
def log_in_from_json(page: Page, filename: str) -> None:
    credentials = load_json(PROJECT_ROOT / filename)["login"]
    LoginAction(page, credentials["username"], credentials["password"]).execute()


@when(step_text('I log in as "{username:q}" with password "{password:q}"'))
def log_in_as(pc_login_page: LoginPage, username: str, password: str) -> None:
    pc_login_page.login(username, password)


@then("I should see the username and password boxes")
def see_login_boxes(pc_login_page: LoginPage) -> None:
    expect(pc_login_page.username).to_be_visible()
    expect(pc_login_page.password).to_be_visible()


@then("I should be logged in to PolicyCenter")
def logged_in(page: Page) -> None:
    expect(account_tab(page)).to_be_visible()


@then("I should not be logged in to PolicyCenter")
def not_logged_in(pc_login_page: LoginPage) -> None:
    expect(pc_login_page.username).to_be_visible()
    expect(account_tab(pc_login_page.page)).to_be_hidden()
