"""Tests for the concrete input classes in ``inputs/``, run against demo_app/inputs.html.

Each control on that page has an HTML default, so ``get_default_value`` has
something to report.
"""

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


@pytest.fixture
def short_expect_timeout():
    """Make failing ``verify`` calls give up quickly instead of after 5 seconds."""
    expect.set_options(timeout=500)
    yield
    expect.set_options(timeout=5_000)


def output(page: Page) -> dict:
    """Values the page itself reports, to confirm the page saw each change."""
    return json.loads(page.get_by_test_id("output").inner_text())


def keys_typed(page: Page, locator) -> None:
    """Record the keys pressed in ``locator`` from now on, in ``window.__keys``."""
    locator.evaluate(
        "el => { window.__keys = []; el.addEventListener('keydown', e => window.__keys.push(e.key)); }"
    )


# --- TextInput -----------------------------------------------------------------


def test_text_input(playground: Page) -> None:
    name = TextInput(playground.get_by_label("Full name"))

    assert name.get_default_value() == "Guest"
    name.verify("Guest")

    name.set_value("Ada Lovelace")
    name.verify("Ada Lovelace")
    assert name.get_value() == "Ada Lovelace"
    assert output(playground)["name"] == "Ada Lovelace"
    assert name.get_default_value() == "Guest"

    name.clear()
    name.verify("")


def test_text_input_fill_types_each_key(playground: Page) -> None:
    box = playground.get_by_label("Full name")
    name = TextInput(box)
    keys_typed(playground, box)

    name.fill("Bob")

    name.verify("Bob")
    assert playground.evaluate("() => window.__keys")[-3:] == ["B", "o", "b"]


def test_text_input_set_value_does_not_type(playground: Page) -> None:
    box = playground.get_by_label("Full name")
    keys_typed(playground, box)

    TextInput(box).set_value("Bob")

    assert playground.evaluate("() => window.__keys") == []


def test_verify_raises_on_mismatch(playground: Page, short_expect_timeout) -> None:
    with pytest.raises(AssertionError):
        TextInput(playground.get_by_label("Full name")).verify("Someone else")


# --- SelectInput -----------------------------------------------------------------


def test_select_input_single(playground: Page) -> None:
    country = SelectInput(playground.get_by_label("Country"))

    assert country.options() == ["", "nz", "ca", "jp"]
    assert country.get_default_value() == "ca"
    country.verify("ca")

    country.fill("nz")
    country.verify("nz")
    assert country.get_label() == "New Zealand"

    country.select_by_label("Japan")
    country.verify("jp")
    assert output(playground)["country"] == "jp"
    assert country.get_default_value() == "ca"

    country.clear()
    country.verify(None)
    assert country.get_value() is None


def test_select_input_multiple(playground: Page) -> None:
    languages = SelectInput(playground.get_by_label("Languages"))

    assert languages.is_multiple()
    assert languages.get_default_value() == ["py", "go"]
    languages.verify(["py", "go"])

    languages.fill(["js"])
    languages.verify(["js"])
    assert languages.get_label() == ["JavaScript"]
    assert output(playground)["languages"] == ["js"]

    languages.clear()
    languages.verify([])


def test_select_default_is_first_option_when_none_marked(page: Page) -> None:
    page.set_content("<select><option value='a'>A</option><option value='b'>B</option></select>")

    assert SelectInput(page.locator("select")).get_default_value() == "a"


# --- RadioInput -----------------------------------------------------------------


def test_radio_input(playground: Page) -> None:
    plan = RadioInput(playground.locator("#plan"))

    assert plan.get_default_value() == "pro"
    plan.verify("pro")

    plan.fill("free")
    plan.verify("free")

    plan.select_by_label("Team")
    plan.verify("team")
    assert output(playground)["plan"] == "team"
    assert plan.get_default_value() == "pro"

    plan.clear()
    plan.verify(None)
    assert plan.get_value() is None
    assert output(playground)["plan"] is None


def test_radio_default_is_none_when_none_checked(page: Page) -> None:
    page.set_content("<div id='g'><input type='radio' name='x' value='a'><input type='radio' name='x' value='b'></div>")

    assert RadioInput(page.locator("#g")).get_default_value() is None


# --- DateInput ------------------------------------------------------------------


def test_date_input(playground: Page) -> None:
    start = DateInput(playground.get_by_label("Start date"))

    assert start.get_default_value() == date(2026, 1, 1)
    start.verify(date(2026, 1, 1))

    start.fill(date(2026, 12, 1))
    start.verify("2026-12-01")
    assert start.get_value() == date(2026, 12, 1)

    start.set_value("2027-01-15")
    start.verify(date(2027, 1, 15))
    assert output(playground)["start"] == "2027-01-15"

    start.clear()
    start.verify(None)
    assert start.get_value() is None
    assert start.get_default_value() == date(2026, 1, 1)


def test_date_input_rejects_bad_string(playground: Page) -> None:
    with pytest.raises(ValueError):
        DateInput(playground.get_by_label("Start date")).set_value("15/01/2027")


# --- CheckboxInput --------------------------------------------------------------


def test_checkbox_input(playground: Page) -> None:
    newsletter = CheckboxInput(playground.get_by_label("Subscribe to newsletter"))

    assert newsletter.get_default_value() is True
    newsletter.verify(True)

    newsletter.fill(False)
    newsletter.verify(False)
    assert output(playground)["newsletter"] is False

    newsletter.fill(False)  # already unchecked: no click, stays unchecked
    newsletter.verify(False)

    newsletter.set_value(True)
    newsletter.verify(True)

    newsletter.clear()
    newsletter.verify(False)
    assert newsletter.get_default_value() is True


# --- AutocompleteInput ----------------------------------------------------------


def test_autocomplete_input(playground: Page) -> None:
    city = AutocompleteInput(
        playground.get_by_role("combobox", name="City"),
        suggestions=playground.get_by_role("listbox", name="City suggestions").get_by_role("option"),
    )

    assert city.get_default_value() == "Auckland"
    city.verify("Auckland")

    city.type_query("to")
    expect(city.suggestions).to_have_count(2)
    assert city.suggestion_texts() == ["Toronto", "Tokyo"]

    city.fill("Tokyo", query="to")
    city.verify("Tokyo")
    assert output(playground)["city"] == "Tokyo"
    expect(city.suggestions).to_have_count(0)

    city.set_value("Wellington")
    city.verify("Wellington")
    assert city.get_default_value() == "Auckland"

    city.clear()
    city.verify("")


def test_autocomplete_uses_page_options_by_default(playground: Page) -> None:
    city = AutocompleteInput(playground.get_by_role("combobox", name="City"))

    city.fill("Austin", query="au")
    city.verify("Austin")


# --- Defaults survive a form reset -------------------------------------------------


def test_form_reset_restores_every_default(playground: Page) -> None:
    controls = [
        TextInput(playground.get_by_label("Full name")),
        SelectInput(playground.get_by_label("Country")),
        SelectInput(playground.get_by_label("Languages")),
        RadioInput(playground.locator("#plan")),
        DateInput(playground.get_by_label("Start date")),
        CheckboxInput(playground.get_by_label("Subscribe to newsletter")),
        AutocompleteInput(playground.get_by_role("combobox", name="City")),
    ]
    for control in controls:
        control.clear()

    playground.locator("#profile-form").evaluate("form => form.reset()")

    for control in controls:
        control.verify(control.get_default_value())
