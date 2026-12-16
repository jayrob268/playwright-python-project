# playwright-python-project

End-to-end browser tests written with [Playwright for Python](https://playwright.dev/python/) and
[pytest](https://docs.pytest.org/), using the Page Object Model. The tests are written in Cucumber's
Gherkin syntax (`.feature` files) and run by [pytest-bdd](https://pytest-bdd.readthedocs.io/).

The tests cover two apps:

- **Guidewire PolicyCenter** (`features/login.feature` and `features/new_account.feature`, tagged
  `@policycenter`): runs against the environment set as `base_url`, with the credentials under `"login"` and
  the new person's details under `"account"` in `data.json`. The repository holds dummy values for all of
  these (`https://policycenter.example.com`, `your-username` / `your-password`, a made-up person). Put real ones
  in your local copy and don't commit them.
- **A bundled demo app** (`demo_app/`, a login screen, a todo list and an inputs playground; every other
  feature, tagged `@demo`): the test run serves it on a local port and points those scenarios at it,
  whatever `base_url` is set to.

## Layout

```
demo_app/index.html          # app under test (static HTML + JS)
demo_app/inputs.html         # playground page with one of each input type
data.json                    # JSON test data that inputs can fill themselves from
abstract/                    # abstract base classes: AbstractPage, AbstractInput, AbstractForm, AbstractAction
inputs/                      # AbstractInput subclasses: text, select, checkbox, radio, date, autocomplete
forms/                       # AbstractForm subclasses, one per file
  login_form.py              #   PolicyCenter login
  person_account_form.py     #   PolicyCenter new person account
  demo_login_form.py         #   demo app sign-in
  todo_form.py               #   demo app new todo
pages/                       # page objects and actions built on abstract/, using forms/ and inputs/
  login_page.py              #   PolicyCenter login (LoginPage)
  new_account_page.py        #   PolicyCenter "Enter Account Information" (NewAccountPage)
  demo_login_page.py         #   demo app sign-in (DemoLoginPage)
  actions.py                 #   PolicyCenter: LoginAction, OpenNewAccountAction, CreatePersonAccountAction
                             #   demo app: DemoLoginAction, AddTodosAction
features/                    # Gherkin scenarios
  login.feature              #   PolicyCenter login (@policycenter)
  new_account.feature        #   PolicyCenter: creating a person account (@policycenter)
  demo_login.feature         #   demo app: signing in and out
  todos.feature              #   adding, completing and deleting todos
  page_objects.feature       #   forms and actions built on the abstract classes
  inputs.feature             #   every input class
  api.feature                #   HTTP checks with Playwright's API client
tests/                       # step definitions, one test_<name>.py per feature file
  conftest.py                #   fixtures (demo server, base_url) and steps shared by several features
  support.py                 #   step-pattern and helper functions
.github/workflows/           # CI workflow that runs the suite on every push / PR
```

## Writing scenarios

Each `features/<name>.feature` file is loaded by `tests/test_<name>.py` with
`scenarios("<name>.feature")`, and that module defines the steps only that feature uses.
Steps used by more than one feature live in `tests/conftest.py`.

```gherkin
Scenario: Signing in with valid credentials
  Given I am on the sign-in page
  When I sign in as "demo" with password "password"
  Then I should see the todo list
```

```python
@when(step_text('I sign in as "{username:q}" with password "{password:q}"'))
def sign_in(login_page: LoginPage, username: str, password: str) -> None:
    login_page.login(username, password)
```

Any feature can click a button by its label with the shared step
`When I click the "<label>" button` (or `Given I have clicked the "<label>" button`). It matches the
button's accessible name exactly, waits until the button is there and enabled, then clicks it:

```gherkin
When I click the "Search" button
And I click the "Create New Account" button
```

`step_text` is a `parsers.parse` pattern in which `{name:q}` matches the text between double quotes,
including an empty string. A step whose name appears in no step module fails with `StepDefinitionNotFoundError`.

## Test data from JSON

Every input's `fill()` takes either a plain value or JSON test data. Give the input a `key`
naming its entry in the data; dots reach into nested objects:

```python
country = SelectInput(page.get_by_label("Country"), key="profile.country")

country.fill("jp")                      # a plain value
country.fill("data.json")               # a path: a str ending in .json, or any os.PathLike
country.fill(Path("data.json"))
country.fill(json.load(open("data.json")))   # JSON that is already loaded
```

All three JSON forms fill in `data["profile"]["country"]` from `data.json`. JSON values map
directly onto the inputs: `true`/`false` for checkboxes, a list for a multi-select, a
`"YYYY-MM-DD"` string for dates.

- An input without a `key` raises `ValueError` when given JSON data.
- A missing key raises `KeyError`.
- A missing file raises `FileNotFoundError`.
- Text ending in `.json` is always treated as a file path, never typed as text.

## Generated test data (Faker)

`AbstractPage.faker` is one [Faker](https://faker.readthedocs.io/) instance shared by every page object.
Pages pass it to their forms, and the forms use it to give their inputs a `default`: the value `fill()`
enters when it is given nothing.

```python
form = NewAccountPage(page).start_person_account()
form.defaults()        # {'first_name': 'Gráinne', 'last_name': 'Whalen', 'email': 'grainne.whalen.9935@example.com', ...}
form.fill()            # enters those made-up details
form.fill(load_json("data.json")["account"])   # or your own data, as before

CreatePersonAccountAction(page).execute()      # a whole account for a made-up person
```

- `PersonAccountForm` generates every field: name, a matching email at `example.com`, a date of birth
  (age 18 to 80, dd/mm/yyyy), gender, an address and a home number. `TodoForm` generates the todo text.
- The login forms have no defaults: credentials always come from your test data.
- `FAKER_LOCALE` sets the locale (default `en_IE`). `FAKER_SEED` makes every run generate the same
  values, which helps when re-running a failure: `FAKER_SEED=42 pytest -m policycenter`.
- An input's `default` is not `get_default_value()`, which reads the value the page itself starts with.
- `fill()` on an input with no value and no default raises `ValueError`.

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
pytest -m policycenter              # only the PolicyCenter scenarios
pytest -m demo                      # only the demo app scenarios (what CI runs)
pytest -k todo                      # filter by scenario name
pytest --gherkin-terminal-reporter -v   # report results by feature and scenario
```

### Base URL

`base_url` is the PolicyCenter environment the `@policycenter` scenarios run against. `pyproject.toml`
sets a dummy one. Set your real environment with one of these. Where more than one is set, the first
in this list wins:

```bash
pytest --base-url https://staging.example.com           # 1. command line
PYTEST_BASE_URL=https://staging.example.com pytest      # 2. environment variable
```

```toml
# 3. pyproject.toml, for every run
[tool.pytest.ini_options]
base_url = "https://staging.example.com"
```

`@demo` scenarios ignore `base_url` and always use the local demo app.

Page objects use paths relative to it: `LoginPage.path = "/PolicyCenter.do"` opens `<base_url>/PolicyCenter.do`.

On a failure, traces and screenshots are saved to `test-results/`. Open a trace with:

```bash
playwright show-trace test-results/<test-name>/trace.zip
```

To use a Chromium that is already installed rather than one downloaded by Playwright, set
`CHROMIUM_EXECUTABLE_PATH=/path/to/chrome`.

## Demo credentials

Username `demo`, password `password`.
