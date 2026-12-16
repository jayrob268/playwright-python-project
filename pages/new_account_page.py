from __future__ import annotations

from playwright.sync_api import Locator, Page, expect

from abstract import AbstractPage
from forms import PersonAccountForm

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
        self.person_form = PersonAccountForm(page.locator("body"), self.faker)

    def wait_until_loaded(self) -> None:
        expect(self.heading).to_be_visible()

    def start_person_account(self) -> PersonAccountForm:
        """Search (PolicyCenter requires it first), then choose Create New Account > Person."""
        self.search_button.click()
        self.create_new_account_button.click()
        self.person_option.click()
        expect(self.person_form.first_name.locator).to_be_visible()
        return self.person_form
