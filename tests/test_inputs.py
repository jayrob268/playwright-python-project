"""Step definitions for features/inputs.feature.

Values in the feature file are text; ``to_value`` turns them into what each
input class expects (see the feature file's description for the rules).
"""

import json
from datetime import date
from typing import Any, Dict, List, Optional

import pytest
from playwright.sync_api import Page, expect
from pytest_bdd import given, scenarios, then, when

from abstract import AbstractInput, load_json
from inputs import (
    AutocompleteInput,
    CheckboxInput,
    DateInput,
    RadioInput,
    SelectInput,
    TextInput,
)
from tests.support import PROJECT_ROOT, capture, column, step_text

scenarios("inputs.feature")

NONE = "(none)"
CHECKBOX_STATES = {"checked": True, "unchecked": False}


# --- Fixtures and value conversion -------------------------------------------------


@pytest.fixture
def controls(page: Page) -> Dict[str, AbstractInput]:
    """Every control on demo_app/inputs.html, by the name the feature file uses."""
    return {
        "Full name": TextInput(page.get_by_label("Full name"), key="profile.name"),
        "Country": SelectInput(page.get_by_label("Country"), key="profile.country"),
        "Languages": SelectInput(page.get_by_label("Languages"), key="profile.languages"),
        "Plan": RadioInput(page.locator("#plan"), key="profile.plan"),
        "Start date": DateInput(page.get_by_label("Start date"), key="profile.start"),
        "Newsletter": CheckboxInput(page.get_by_label("Subscribe to newsletter"), key="profile.newsletter"),
        "City": AutocompleteInput(
            page.get_by_role("combobox", name="City"),
            suggestions=page.get_by_role("listbox", name="City suggestions").get_by_role("option"),
            key="profile.city",
        ),
    }


def to_value(control: AbstractInput, text: str) -> Any:
    """Turn a value written in the feature file into what ``control`` uses."""
    if isinstance(control, CheckboxInput):
        return CHECKBOX_STATES[text]
    if isinstance(control, SelectInput) and control.is_multiple():
        return [] if text in ("", NONE) else [part.strip() for part in text.split(",")]
    if isinstance(control, (SelectInput, RadioInput, DateInput)) and text == NONE:
        return None
    return text


def comparable(value: Any) -> Any:
    """Dates come back as ``date`` objects; compare them as ISO strings."""
    return value.isoformat() if isinstance(value, date) else value


def as_text(value: Any) -> Optional[str]:
    return ", ".join(value) if isinstance(value, list) else value


# --- Given -----------------------------------------------------------------------


@given("I am on the inputs playground")
def on_playground(page: Page) -> None:
    page.goto("/inputs.html")


@given("a page containing:")
def page_containing(page: Page, docstring: str) -> None:
    page.set_content(docstring)


@given(step_text('I record the keys pressed in "{name:q}"'))
def record_keys(controls, name: str) -> None:
    controls[name].locator.evaluate(
        "el => { window.__keys = []; el.addEventListener('keydown', e => window.__keys.push(e.key)); }"
    )


@given("I have cleared every control")
def clear_every_control(controls) -> None:
    for control in controls.values():
        control.clear()


# --- When ------------------------------------------------------------------------


@given(step_text('I have set "{name:q}" to "{value:q}"'))
@when(step_text('I set "{name:q}" to "{value:q}"'))
def set_value(controls, name: str, value: str) -> None:
    control = controls[name]
    control.set_value(to_value(control, value))


@when(step_text('I fill "{name:q}" with "{value:q}"'))
def fill(controls, name: str, value: str) -> None:
    control = controls[name]
    control.fill(to_value(control, value))


@when(step_text('I clear "{name:q}"'))
def clear(controls, name: str) -> None:
    controls[name].clear()


@when("I reset the form")
def reset_form(page: Page) -> None:
    page.locator("#profile-form").evaluate("form => form.reset()")


@when(step_text('I choose "{label:q}" from "{name:q}" by label'))
def choose_by_label(controls, label: str, name: str) -> None:
    controls[name].select_by_label(label)


@when(step_text('I try to set "{name:q}" to "{value:q}"'), target_fixture="error")
def try_set_value(controls, name: str, value: str) -> Optional[Exception]:
    control = controls[name]
    return capture(control.set_value, to_value(control, value))


@when(step_text('I verify that "{name:q}" holds "{value:q}"'), target_fixture="error")
def try_verify(controls, name: str, value: str) -> Optional[Exception]:
    control = controls[name]
    return capture(control.verify, to_value(control, value))


@when(step_text('I type "{query:q}" into "{name:q}"'))
def type_query(controls, query: str, name: str) -> None:
    controls[name].type_query(query)


@when(step_text('I pick "{value:q}" from "{name:q}" after typing "{query:q}"'))
def pick_suggestion(controls, value: str, name: str, query: str) -> None:
    controls[name].fill(value, query=query)


@when(step_text('I pick "{value:q}" from "{name:q}" after typing "{query:q}" using the default suggestions'))
def pick_default_suggestion(controls, value: str, name: str, query: str) -> None:
    AutocompleteInput(controls[name].locator).fill(value, query=query)


# --- Default values ---------------------------------------------------------------


@given(step_text('"{name:q}" has the default "{value:q}"'))
def give_default(controls, name: str, value: str) -> None:
    control = controls[name]
    control.default = to_value(control, value)


@when(step_text('I fill "{name:q}" without a value'))
def fill_without_value(controls, name: str) -> None:
    controls[name].fill()


@when(step_text('I try to fill "{name:q}" without a value'), target_fixture="error")
def try_fill_without_value(controls, name: str) -> Optional[Exception]:
    return capture(controls[name].fill)


# --- Filling from JSON data -------------------------------------------------------


def json_argument(how: str, filename: str) -> Any:
    """What to pass to ``fill``: a loaded dict, a ``Path``, or the path as a string."""
    path = PROJECT_ROOT / filename
    return {"loaded": load_json(path), "Path": path, "str": str(path)}[how]


@when(step_text('I fill "{name:q}" from "{filename:q}" given as a {how:w}'))
def fill_from_json(controls, name: str, filename: str, how: str) -> None:
    controls[name].fill(json_argument(how, filename))


@when(step_text('I fill every control from "{filename:q}"'))
def fill_every_control_from_json(controls, filename: str) -> None:
    data = load_json(PROJECT_ROOT / filename)
    for control in controls.values():
        control.fill(data)


@when(step_text('I try to fill "{name:q}" from "{filename:q}"'), target_fixture="error")
def try_fill_from_file(controls, name: str, filename: str) -> Optional[Exception]:
    return capture(controls[name].fill, PROJECT_ROOT / filename)


@when(step_text('I try to fill "{name:q}" from the JSON:'), target_fixture="error")
def try_fill_from_json_text(controls, name: str, docstring: str) -> Optional[Exception]:
    return capture(controls[name].fill, json.loads(docstring))


@when(step_text('I try to fill a text box without a key from "{filename:q}"'), target_fixture="error")
def try_fill_without_key(page: Page, filename: str) -> Optional[Exception]:
    return capture(TextInput(page.get_by_label("Full name")).fill, PROJECT_ROOT / filename)


@then("the page should see:")
def page_sees_all(page: Page, docstring: str) -> None:
    reported = json.loads(page.get_by_test_id("output").inner_text())
    assert reported == json.loads(docstring)


# --- Then ------------------------------------------------------------------------


@then(step_text('the "{name:q}" control should hold "{value:q}"'))
def control_holds(controls, name: str, value: str) -> None:
    control = controls[name]
    expected = to_value(control, value)
    control.verify(expected)
    assert comparable(control.get_value()) == expected


@then(step_text('the "{name:q}" default value should be "{value:q}"'))
@then(step_text('the "{name:q}" default value should still be "{value:q}"'))
def default_value(controls, name: str, value: str) -> None:
    control = controls[name]
    assert comparable(control.get_default_value()) == to_value(control, value)


@then("every control should hold its default value")
def every_control_at_default(controls) -> None:
    for control in controls.values():
        control.verify(control.get_default_value())


@then(step_text('the page should see "{field:q}" as {seen}'))
def page_sees(page: Page, field: str, seen: str) -> None:
    reported = json.loads(page.get_by_test_id("output").inner_text())
    assert reported[field] == json.loads(seen)


@then(step_text('the last keys pressed should be "{keys:q}"'))
def last_keys(page: Page, keys: str) -> None:
    expected: List[str] = [key.strip() for key in keys.split(",")]
    assert page.evaluate("() => window.__keys")[-len(expected):] == expected


@then("no keys should have been pressed")
def no_keys(page: Page) -> None:
    assert page.evaluate("() => window.__keys") == []


@then(step_text('the "{name:q}" options should be:'))
def options_are(controls, name: str, datatable) -> None:
    assert controls[name].options() == column(datatable)


@then(step_text('the "{name:q}" control should show the label "{label:q}"'))
def shows_label(controls, name: str, label: str) -> None:
    assert as_text(controls[name].get_label()) == label


@then(step_text('the select "{selector:q}" should default to "{value:q}"'))
def select_defaults_to(page: Page, selector: str, value: str) -> None:
    assert SelectInput(page.locator(selector)).get_default_value() == value


@then(step_text('the radio group "{selector:q}" should default to nothing'))
def radio_defaults_to_nothing(page: Page, selector: str) -> None:
    assert RadioInput(page.locator(selector)).get_default_value() is None


@then(step_text('the "{name:q}" suggestions should be:'))
def suggestions_are(controls, name: str, datatable) -> None:
    city = controls[name]
    expect(city.suggestions).to_have_count(len(datatable))
    assert city.suggestion_texts() == column(datatable)


@then(step_text('the "{name:q}" suggestions should be hidden'))
def suggestions_hidden(controls, name: str) -> None:
    expect(controls[name].suggestions).to_have_count(0)
