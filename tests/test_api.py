from playwright.sync_api import APIRequestContext, Playwright
import pytest


@pytest.fixture
def api(playwright: Playwright, base_url: str):
    context: APIRequestContext = playwright.request.new_context(base_url=base_url)
    yield context
    context.dispose()


def test_index_is_served(api: APIRequestContext) -> None:
    response = api.get("/")

    assert response.ok
    assert "text/html" in response.headers["content-type"]
    assert "<title>Demo Todo App</title>" in response.text()


def test_missing_page_returns_404(api: APIRequestContext) -> None:
    response = api.get("/does-not-exist")

    assert response.status == 404
