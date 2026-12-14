from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from playwright.sync_api import Locator, Page, expect

from abstract import AbstractForm, AbstractInput, AbstractPage
from inputs import SelectInput, TextInput

BLANK_AREA = "#gw-center-bottom-section"
"""An empty part of the PolicyCenter screen. Clicking it moves focus out of a field,
which makes PolicyCenter accept the value and refresh the screen."""


class PersonAccountForm(AbstractForm):
    """The person details on PolicyCenter's "Create account" screen.

    Field names match the keys under ``"account"`` in data.json. ``fill`` enters
    them in the order below, clicking a blank area after each one so PolicyCenter
    accepts it, and runs the address autofill after the address search.
    """

    def __init__(self, root: Locator) -> None:
        super().__init__(root)
        self.email = TextInput(root.get_by_role("textbox", name="Email Address"), key="account.email")
        self.first_name = TextInput(root.get_by_role("textbox", name="First Name"), key="account.first_name")
        self.last_name = TextInput(root.get_by_role("textbox", name="Last Name"), key="account.last_name")
        # A text box in PolicyCenter's own date format (e.g. "01/04/1990"), not an <input type="date">.
        self.date_of_birth = TextInput(root.get_by_role("textbox", name="date input"), key="account.date_of_birth")
        self.gender = SelectInput(root.get_by_label("Gender"), key="account.gender")
        self.address = TextInput(root.locator('input[name$="AddressSearch_Ext"]'), key="account.address")
        self.home_number = TextInput(root.get_by_role("textbox", name="Home Number"), key="account.home_number")
        self.autofill_button: Locator = root.get_by_role("button", name="Autofill based on existing")
        self.update_button: Locator = root.get_by_role("button", name="Update")
        self.blank_area: Locator = root.locator(BLANK_AREA)

    @property
    def fields(self) -> Mapping[str, AbstractInput]:
        return {
            "email": self.email,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "date_of_birth": self.date_of_birth,
            "gender": self.gender,
            "address": self.address,
            "home_number": self.home_number,
        }

    def fill(self, data: Mapping[str, Any]) -> None:
        """Enter the given fields in screen order. Fields left out are skipped."""
        unknown = set(data) - set(self.fields)
        if unknown:
            raise KeyError(f"{type(self).__name__} has no field(s) {sorted(unknown)}")
        for name, control in self.fields.items():
            if name not in data:
                continue
            control.set_value(data[name])
            self.blank_area.click()
            if name == "address":
                self.autofill_button.click()

    def submit(self) -> None:
        self.update_button.click()


class NewAccountPage(AbstractPage):
    """PolicyCenter's "Enter Account Information" screen (Account tab > New Account).

    PolicyCenter has no address for this screen, so reach it with
    ``OpenNewAccountAction`` rather than ``open()``.
    """

    path = "/PolicyCenter.do"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.heading: Locator = page.get_by_role("heading", name="Enter Account Information")
        self.search_button: Locator = page.get_by_role("button", name="Search")
        self.create_new_account_button: Locator = page.get_by_role("button", name="Create New Account")
        self.person_option: Locator = page.get_by_role("menuitem", name="Person")
        self.person_form = PersonAccountForm(page.locator("body"))

    def wait_until_loaded(self) -> None:
        expect(self.heading).to_be_visible()

    def start_person_account(self) -> PersonAccountForm:
        """Search (PolicyCenter requires it first), then choose Create New Account > Person."""
        self.search_button.click()
        self.create_new_account_button.click()
        self.person_option.click()
        expect(self.person_form.first_name.locator).to_be_visible()
        return self.person_form
