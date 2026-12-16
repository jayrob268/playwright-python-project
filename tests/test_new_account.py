"""Step definitions for features/new_account.feature (PolicyCenter)."""

from playwright.sync_api import Page, expect
from pytest_bdd import given, scenarios, then, when

from abstract import load_json
from pages import (
    CreatePersonAccountAction,
    LoginAction,
    LoginPage,
    NewAccountPage,
    OpenNewAccountAction,
    PersonAccountForm,
)
from tests.support import PROJECT_ROOT, step_text

scenarios("new_account.feature")


@given(step_text('I am logged in to PolicyCenter with the credentials from "{filename:q}"'))
def logged_in(page: Page, filename: str) -> None:
    credentials = load_json(PROJECT_ROOT / filename)["login"]
    LoginPage(page).open()
    LoginAction(page, credentials["username"], credentials["password"]).execute()


@given("I have opened the New Account screen", target_fixture="new_account_page")
@when("I open the New Account screen", target_fixture="new_account_page")
def open_new_account(page: Page) -> NewAccountPage:
    return OpenNewAccountAction(page).execute()


@given("I have started a new person account", target_fixture="person_form")
@when("I start a new person account", target_fixture="person_form")
def start_person_account(new_account_page: NewAccountPage) -> PersonAccountForm:
    return new_account_page.start_person_account()


@when(step_text('I choose "{label:q}" from the menu'), target_fixture="person_form")
def choose_menu_item(page: Page, label: str) -> PersonAccountForm:
    page.get_by_role("menuitem", name=label, exact=True).click()
    return NewAccountPage(page).person_form


@when(step_text('I create a person account with the details from "{filename:q}"'))
def create_person_account(page: Page, filename: str) -> None:
    details = load_json(PROJECT_ROOT / filename)["account"]
    CreatePersonAccountAction(page, details).execute()


@when("I create a person account with generated details")
def create_generated_person_account(page: Page) -> None:
    CreatePersonAccountAction(page).execute()


@when("I fill the person account form with its generated details")
def fill_person_form_with_defaults(person_form: PersonAccountForm) -> None:
    person_form.fill()


@then("the person account form should hold its generated details")
def person_form_holds_defaults(person_form: PersonAccountForm) -> None:
    defaults = person_form.defaults()
    assert set(defaults) == set(person_form.fields), "every field should have a generated default"
    for name, value in defaults.items():
        person_form.field(name).verify(value)


@when("I fill the person account form with:")
def fill_person_form(person_form: PersonAccountForm, datatable) -> None:
    person_form.fill(dict(datatable))


@then(step_text('I should see the "{heading:q}" screen'))
def see_screen(page: Page, heading: str) -> None:
    expect(page.get_by_role("heading", name=heading)).to_be_visible()


@then("I should see the person account form")
def see_person_form(person_form: PersonAccountForm) -> None:
    for control in person_form.fields.values():
        expect(control.locator).to_be_visible()


@then("the person account form should hold:")
def person_form_holds(person_form: PersonAccountForm, datatable) -> None:
    for name, value in datatable:
        person_form.field(name).verify(value)


@then("the person account should be created")
def account_created(new_account_page: NewAccountPage) -> None:
    expect(new_account_page.heading).to_be_hidden()
