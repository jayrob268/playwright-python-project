from __future__ import annotations

import re
import unicodedata
from collections.abc import Mapping
from typing import Any, Optional

from faker import Faker
from playwright.sync_api import Locator

from abstract import AbstractForm, AbstractInput
from inputs import SelectInput, TextInput

BLANK_AREA = "#gw-center-bottom-section"
"""An empty part of the PolicyCenter screen. Clicking it moves focus out of a field,
which makes PolicyCenter accept the value and refresh the screen."""


def _ascii(name: str) -> str:
    """Lower-case ASCII letters only, for an email address: "Seán O'Brien" gives "seanobrien"."""
    plain = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z]", "", plain.lower())


class PersonAccountForm(AbstractForm):
    """The person details on PolicyCenter's "Create account" screen.

    Field names match the keys under ``"account"`` in data.json. ``fill`` enters
    them in the order below, clicking a blank area after each one so PolicyCenter
    accepts it, and runs the address autofill after the address search.

    Every field gets a default from Faker, so ``fill()`` with no data enters a
    complete, made-up person. ``defaults()`` shows what it will enter.
    """

    def __init__(self, root: Locator, faker: Optional[Faker] = None) -> None:
        super().__init__(root, faker)
        fake = self.faker
        first_name, last_name = fake.first_name(), fake.last_name()
        self.email = TextInput(
            root.get_by_role("textbox", name="Email Address"),
            key="account.email",
            default=f"{_ascii(first_name)}.{_ascii(last_name)}.{fake.numerify('####')}@example.com",
        )
        self.first_name = TextInput(
            root.get_by_role("textbox", name="First Name"), key="account.first_name", default=first_name
        )
        self.last_name = TextInput(
            root.get_by_role("textbox", name="Last Name"), key="account.last_name", default=last_name
        )
        # A text box in PolicyCenter's own date format (e.g. "01/04/1990"), not an <input type="date">.
        self.date_of_birth = TextInput(
            root.get_by_role("textbox", name="date input"),
            key="account.date_of_birth",
            default=fake.date_of_birth(minimum_age=18, maximum_age=80).strftime("%d/%m/%Y"),
        )
        self.gender = SelectInput(
            root.get_by_label("Gender"), key="account.gender", default=fake.random_element(["M", "F"])
        )
        self.address = TextInput(
            root.locator('input[name$="AddressSearch_Ext"]'),
            key="account.address",
            default=f"{fake.random_int(1, 199)} {fake.street_name()}",
        )
        self.home_number = TextInput(
            root.get_by_role("textbox", name="Home Number"),
            key="account.home_number",
            default=fake.numerify("0%########"),
        )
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

    def fill(self, data: Optional[Mapping[str, Any]] = None) -> None:
        """Enter the given fields in screen order. Fields left out are skipped.

        With no ``data``, enter every field's Faker default.
        """
        if data is None:
            data = self.defaults()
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
