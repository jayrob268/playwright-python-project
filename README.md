# playwright-python-project

End-to-end browser tests written with [Playwright for Python](https://playwright.dev/python/) and
[pytest](https://docs.pytest.org/), using the Page Object Model.

The repo includes a small self-contained demo app (`demo_app/`, a login screen and a todo list). The test
suite starts it on a local HTTP server automatically, so the tests need no external site.

## Layout

```
demo_app/index.html     # app under test (static HTML + JS)
demo_app/inputs.html    # playground page with one of each input type
abstract/               # abstract base classes: AbstractPage, AbstractInput, AbstractForm, AbstractAction
inputs/                 # AbstractInput subclasses: text, select, checkbox, radio, date, autocomplete
pages/                  # concrete page objects, forms, inputs and actions built on abstract/
tests/conftest.py       # fixtures: local server / base_url, page-object fixtures
tests/test_login.py     # UI tests: login, invalid credentials, logout
tests/test_todos.py     # UI tests: add, complete, delete todos
tests/test_abstractions.py  # tests for the forms, inputs and actions
tests/test_inputs.py    # tests for each input class
tests/test_api.py       # API tests using Playwright's APIRequestContext
.github/workflows/      # CI workflow that runs the suite on every push / PR
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m playwright install chromium
```

## Running tests

```bash
pytest                              # headless Chromium (default from pyproject.toml)
pytest --headed --slowmo 300        # watch the browser
pytest --browser firefox            # another engine (run `playwright install firefox` first)
pytest -k todo                      # filter by name
pytest --base-url https://staging.example.com   # point at a deployed copy of the app
```

On a failure, traces and screenshots are saved to `test-results/`. Open a trace with:

```bash
playwright show-trace test-results/<test-name>/trace.zip
```

To use a Chromium that is already installed rather than one downloaded by Playwright, set
`CHROMIUM_EXECUTABLE_PATH=/path/to/chrome`.

## Demo credentials

Username `demo`, password `password`.
