"""Fixtures and the step definitions shared by several feature files."""

import functools
import os
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Optional

import pytest
from playwright.sync_api import Page, expect
from pytest_bdd import given, then, when

from pages import DemoLoginAction, DemoLoginPage, TodoPage
from tests.support import capture, column, step_text

DEMO_APP_DIR = Path(__file__).resolve().parent.parent / "demo_app"
PASSWORDS = {"demo": "password"}  # the demo app's built-in account
DEFAULT_EXPECT_TIMEOUT_MS = 5_000


# --- Fixtures -------------------------------------------------------------------


class _QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):  # noqa: A002 - silence request logging
        pass


DEMO_URL_KEY = pytest.StashKey[str]()
DEMO_SERVER_KEY = pytest.StashKey[ThreadingHTTPServer]()


def pytest_configure(config: pytest.Config) -> None:
    """Serve demo_app/ on a local port for the whole run."""
    handler = functools.partial(_QuietHandler, directory=str(DEMO_APP_DIR))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    config.stash[DEMO_SERVER_KEY] = server
    config.stash[DEMO_URL_KEY] = f"http://127.0.0.1:{server.server_address[1]}"


def pytest_unconfigure(config: pytest.Config) -> None:
    server = config.stash.get(DEMO_SERVER_KEY, None)
    if server is not None:
        server.shutdown()
        server.server_close()


def pytest_collection_modifyitems(config: pytest.Config, items: list) -> None:
    """Point the browser of every @demo scenario at the local demo app, whatever base_url is."""
    demo_url = config.stash[DEMO_URL_KEY]
    for item in items:
        if item.get_closest_marker("demo"):
            item.add_marker(pytest.mark.browser_context_args(base_url=demo_url))


@pytest.fixture(scope="session")
def demo_url(pytestconfig: pytest.Config) -> str:
    """URL of the local demo app."""
    return pytestconfig.stash[DEMO_URL_KEY]


@pytest.fixture(scope="session")
def base_url(request, demo_url: str) -> str:
    """The URL of the app under test (PolicyCenter); the demo app when none is configured.

    Set it, highest priority first, with ``--base-url``, the ``PYTEST_BASE_URL``
    environment variable, or ``base_url`` under ``[tool.pytest.ini_options]``.
    @demo scenarios always use the demo app, whatever this is set to.
    """
    return request.config.getoption("base_url", default=None) or request.config.getini("base_url") or demo_url


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args):
    """Allow pointing at a pre-installed browser via CHROMIUM_EXECUTABLE_PATH."""
    executable = os.environ.get("CHROMIUM_EXECUTABLE_PATH")
    if executable:
        return {**browser_type_launch_args, "executable_path": executable}
    return browser_type_launch_args


@pytest.fixture
def restore_expect_timeout():
    """Put Playwright's expect timeout back after a scenario changes it."""
    yield
    expect.set_options(timeout=DEFAULT_EXPECT_TIMEOUT_MS)


@pytest.fixture
def error() -> Optional[Exception]:
    """The exception a "When I try ..." step caught. Steps replace this default."""
    return None


# --- Shared steps -----------------------------------------------------------------


@given("I am on the sign-in page", target_fixture="login_page")
def on_sign_in_page(page: Page) -> DemoLoginPage:
    return DemoLoginPage(page).open()


@given(step_text('I am signed in as "{username:q}"'), target_fixture="todo_page")
def signed_in(page: Page, username: str) -> TodoPage:
    DemoLoginPage(page).open()
    return DemoLoginAction(page, username, PASSWORDS[username]).execute()


@given(step_text("Playwright assertions time out after {ms:d} ms"))
def short_expect_timeout(restore_expect_timeout, ms: int) -> None:
    expect.set_options(timeout=ms)


@given("I have added the todos:")
@when("I add the todos:")
def add_todos(todo_page: TodoPage, datatable) -> None:
    todo_page.add(*column(datatable))


@given(step_text('I have added the todo "{text:q}"'))
@when(step_text('I add the todo "{text:q}"'))
def add_todo(todo_page: TodoPage, text: str) -> None:
    todo_page.add(text)


def click_button(page: Page, label: str) -> None:
    """Click the button whose accessible name is exactly ``label``.

    Waits until the button is there and enabled first (PolicyCenter enables some
    buttons only after an earlier step), and fails with a clear message if it
    never is.
    """
    button = page.get_by_role("button", name=label, exact=True)
    expect(button).to_be_enabled()
    button.click()


@given(step_text('I have clicked the "{label:q}" button'))
@when(step_text('I click the "{label:q}" button'))
def click_button_step(page: Page, label: str) -> None:
    click_button(page, label)


@when(step_text('I try to click the "{label:q}" button'), target_fixture="error")
def try_click_button(page: Page, label: str) -> Optional[Exception]:
    return capture(click_button, page, label)


@then(step_text('the page title should be "{title:q}"'))
def page_title(page: Page, title: str) -> None:
    expect(page).to_have_title(title)


@then("I should see the todo list")
def see_todo_list(page: Page) -> None:
    expect(TodoPage(page).heading).to_be_visible()


@then(step_text('the counter should read "{text:q}"'))
def counter_reads(page: Page, text: str) -> None:
    expect(TodoPage(page).count).to_have_text(text)


@then(step_text("it should fail with {error_type:w}"))
def failed_with(error: Optional[Exception], error_type: str) -> None:
    assert error is not None, f"expected {error_type}, but nothing was raised"
    assert type(error).__name__ == error_type, f"expected {error_type}, got {error!r}"


@then(step_text('it should fail with {error_type:w} "{message:q}"'))
def failed_with_message(error: Optional[Exception], error_type: str, message: str) -> None:
    failed_with(error, error_type)
    assert message in str(error), f"{message!r} not in {str(error)!r}"
