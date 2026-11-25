import functools
import os
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest
from playwright.sync_api import Page

from pages import LoginPage, TodoPage

DEMO_APP_DIR = Path(__file__).resolve().parent.parent / "demo_app"


class _QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):  # noqa: A002 - silence request logging
        pass


@pytest.fixture(scope="session")
def base_url(request) -> str:
    """Serve the demo app locally unless --base-url is given on the command line."""
    configured = request.config.getoption("base_url", default=None)
    if configured:
        yield configured
        return

    handler = functools.partial(_QuietHandler, directory=str(DEMO_APP_DIR))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}"
    finally:
        server.shutdown()
        server.server_close()


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args):
    """Allow pointing at a pre-installed browser via CHROMIUM_EXECUTABLE_PATH."""
    executable = os.environ.get("CHROMIUM_EXECUTABLE_PATH")
    if executable:
        return {**browser_type_launch_args, "executable_path": executable}
    return browser_type_launch_args


@pytest.fixture
def login_page(page: Page) -> LoginPage:
    return LoginPage(page).open()


@pytest.fixture
def todo_page(login_page: LoginPage) -> TodoPage:
    login_page.login("demo", "password")
    return TodoPage(login_page.page)
