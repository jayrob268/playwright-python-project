"""Step definitions for features/api.feature."""

import pytest
from playwright.sync_api import APIRequestContext, APIResponse, Playwright
from pytest_bdd import scenarios, then, when

from tests.support import step_text

scenarios("api.feature")


@pytest.fixture
def api(playwright: Playwright, base_url: str):
    context: APIRequestContext = playwright.request.new_context(base_url=base_url)
    yield context
    context.dispose()


@when(step_text('I request "{path:q}"'), target_fixture="response")
def request_path(api: APIRequestContext, path: str) -> APIResponse:
    return api.get(path)


@then(step_text("the response status should be {status:d}"))
def response_status(response: APIResponse, status: int) -> None:
    assert response.status == status


@then(step_text('the "{name:q}" header should contain "{text:q}"'))
def header_contains(response: APIResponse, name: str, text: str) -> None:
    assert text in response.headers[name]


@then(step_text('the response body should contain "{text:q}"'))
def body_contains(response: APIResponse, text: str) -> None:
    assert text in response.text()
