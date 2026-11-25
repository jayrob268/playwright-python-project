"""Tests for the concrete input classes in ``inputs/``, run against demo_app/inputs.html."""

import json
from datetime import date

import pytest
from playwright.sync_api import Page, expect

from inputs import (
    AutocompleteInput,
    CheckboxInput,
    DateInput,
    RadioInput,
    SelectInput,
    TextInput,
)


@pytest.fixture
def playground(page: Page) -> Page:
    page.goto("/inputs.html")
    return page


def output(page: Page) -> dict:
    """Values the page itself reports, to confirm the page saw each change."""
    return json.loads(page.get_by_test_id("output").inner_text())


def test_text_input(playground: Page) -> None:
    name = TextInput(playground.get_by_label("Full name"))

    name.set_value("Ada Lovelace")
    assert name.get_value() == "Ada Lovelace"
    assert output(playground)["name"] == "Ada Lovelace"

    name.clear()
    assert name.get_value() == ""


def test_select_input_single(playground: Page) -> None:
    country = SelectInput(playground.get_by_label("Country"))

    assert country.options() == ["", "nz", "ca", "jp"]

    country.set_value("ca")
    assert country.get_value() == "ca"
    assert country.get_label() == "Canada"

    country.select_by_label("Japan")
    assert country.get_value() == "jp"
    assert output(playground)["country"] == "jp"

    country.clear()
    assert country.get_value() is None


def test_select_input_multiple(playground: Page) -> None:
    languages = SelectInput(playground.get_by_label("Languages"))

    languages.set_value(["py", "go"])
    assert languages.get_value() == ["py", "go"]
    assert languages.get_label() == ["Python", "Go"]
    assert output(playground)["languages"] == ["py", "go"]

    languages.clear()
    assert languages.get_value() == []


def test_radio_input(playground: Page) -> None:
    plan = RadioInput(playground.locator("#plan"))

    assert plan.get_value() is None

    plan.set_value("pro")
    assert plan.get_value() == "pro"

    plan.select_by_label("Team")
    assert plan.get_value() == "team"
    assert output(playground)["plan"] == "team"

    plan.clear()
    assert plan.get_value() is None
    assert output(playground)["plan"] is None


def test_date_input(playground: Page) -> None:
    start = DateInput(playground.get_by_label("Start date"))

    assert start.get_value() is None

    start.set_value(date(2026, 12, 1))
    assert start.get_value() == date(2026, 12, 1)

    start.set_value("2027-01-15")
    assert start.get_value() == date(2027, 1, 15)
    assert output(playground)["start"] == "2027-01-15"

    start.clear()
    assert start.get_value() is None


def test_date_input_rejects_bad_string(playground: Page) -> None:
    with pytest.raises(ValueError):
        DateInput(playground.get_by_label("Start date")).set_value("15/01/2027")


def test_checkbox_input(playground: Page) -> None:
    newsletter = CheckboxInput(playground.get_by_label("Subscribe to newsletter"))

    newsletter.set_value(True)
    assert newsletter.get_value() is True
    assert output(playground)["newsletter"] is True

    newsletter.clear()
    assert newsletter.get_value() is False


def test_autocomplete_input(playground: Page) -> None:
    city = AutocompleteInput(
        playground.get_by_role("combobox", name="City"),
        suggestions=playground.get_by_role("listbox", name="City suggestions").get_by_role("option"),
    )

    city.type_query("to")
    expect(city.suggestions).to_have_count(2)
    assert city.suggestion_texts() == ["Toronto", "Tokyo"]

    city.set_value("Tokyo", query="to")
    assert city.get_value() == "Tokyo"
    assert output(playground)["city"] == "Tokyo"
    expect(city.suggestions).to_have_count(0)

    city.set_value("Wellington")
    assert city.get_value() == "Wellington"

    city.clear()
    assert city.get_value() == ""


def test_autocomplete_uses_page_options_by_default(playground: Page) -> None:
    city = AutocompleteInput(playground.get_by_role("combobox", name="City"))

    city.set_value("Austin", query="au")
    assert city.get_value() == "Austin"
