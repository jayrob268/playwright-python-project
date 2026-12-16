@demo
Feature: Input classes
  Each input class in inputs/ reads, writes, verifies and resets its control.
  Runs against demo_app/inputs.html, where every control has an HTML default.

  Values are written as text:
    - a checkbox is "checked" or "unchecked"
    - a multi-select lists its values separated by commas, e.g. "py, go"
    - "(none)" means nothing is chosen in a select, radio group or date box

  Background:
    Given I am on the inputs playground

  Scenario Outline: Each control starts on its HTML default
    Then the "<control>" default value should be "<default>"
    And the "<control>" control should hold "<default>"

    Examples:
      | control    | default    |
      | Full name  | Guest      |
      | Country    | ca         |
      | Languages  | py, go     |
      | Plan       | pro        |
      | Start date | 2026-01-01 |
      | Newsletter | checked    |
      | City       | Auckland   |

  Scenario Outline: Setting a value
    When I set "<control>" to "<value>"
    Then the "<control>" control should hold "<value>"
    And the page should see "<field>" as <seen>
    And the "<control>" default value should still be "<default>"

    Examples:
      | control    | value        | field      | seen           | default    |
      | Full name  | Ada Lovelace | name       | "Ada Lovelace" | Guest      |
      | Country    | jp           | country    | "jp"           | ca         |
      | Languages  | js, go       | languages  | ["js", "go"]   | py, go     |
      | Plan       | team         | plan       | "team"         | pro        |
      | Start date | 2027-01-15   | start      | "2027-01-15"   | 2026-01-01 |
      | Newsletter | unchecked    | newsletter | false          | checked    |
      | City       | Wellington   | city       | "Wellington"   | Auckland   |

  Scenario Outline: Filling a value the way a user would
    When I fill "<control>" with "<value>"
    Then the "<control>" control should hold "<value>"
    And the page should see "<field>" as <seen>

    Examples:
      | control    | value      | field      | seen         |
      | Full name  | Bob        | name       | "Bob"        |
      | Country    | nz         | country    | "nz"         |
      | Languages  | js         | languages  | ["js"]       |
      | Plan       | free       | plan       | "free"       |
      | Start date | 2026-12-01 | start      | "2026-12-01" |
      | Newsletter | unchecked  | newsletter | false        |
      | City       | Wellington | city       | "Wellington" |

  Scenario Outline: Clearing a control
    When I clear "<control>"
    Then the "<control>" control should hold "<empty>"
    And the page should see "<field>" as <seen>

    Examples:
      | control    | empty     | field      | seen  |
      | Full name  |           | name       | ""    |
      | Country    | (none)    | country    | null  |
      | Languages  | (none)    | languages  | []    |
      | Plan       | (none)    | plan       | null  |
      | Start date | (none)    | start      | ""    |
      | Newsletter | unchecked | newsletter | false |
      | City       |           | city       | ""    |

  Scenario: Resetting the form restores every default
    Given I have cleared every control
    When I reset the form
    Then every control should hold its default value

  Scenario: Verifying the wrong value fails
    Given Playwright assertions time out after 500 ms
    When I verify that "Full name" holds "Someone else"
    Then it should fail with AssertionError

  Scenario: Filling a text box types each key
    Given I record the keys pressed in "Full name"
    When I fill "Full name" with "Bob"
    Then the last keys pressed should be "B, o, b"

  Scenario: Setting a text box does not type
    Given I record the keys pressed in "Full name"
    When I set "Full name" to "Bob"
    Then no keys should have been pressed

  Scenario: Select options are listed in order
    Then the "Country" options should be:
      |    |
      | nz |
      | ca |
      | jp |

  Scenario Outline: Choosing an option by its label
    When I choose "<label>" from "<control>" by label
    Then the "<control>" control should hold "<value>"

    Examples:
      | control | label | value |
      | Country | Japan | jp    |
      | Plan    | Team  | team  |

  Scenario Outline: Reading the label of the selected option
    When I set "<control>" to "<value>"
    Then the "<control>" control should show the label "<label>"

    Examples:
      | control   | value  | label       |
      | Country   | nz     | New Zealand |
      | Languages | py, go | Python, Go  |

  Scenario: A select with no option marked selected defaults to its first option
    Given a page containing:
      """
      <select><option value="a">A</option><option value="b">B</option></select>
      """
    Then the select "select" should default to "a"

  Scenario: A radio group with nothing checked has no default
    Given a page containing:
      """
      <div id="g">
        <input type="radio" name="x" value="a">
        <input type="radio" name="x" value="b">
      </div>
      """
    Then the radio group "#g" should default to nothing

  Scenario: Dates must be in ISO format
    When I try to set "Start date" to "15/01/2027"
    Then it should fail with ValueError

  Scenario: Filling a checkbox that is already in the wanted state leaves it alone
    Given I have set "Newsletter" to "unchecked"
    When I fill "Newsletter" with "unchecked"
    Then the "Newsletter" control should hold "unchecked"

  Scenario: The city box suggests matching cities
    When I type "to" into "City"
    Then the "City" suggestions should be:
      | Toronto |
      | Tokyo   |

  Scenario: Picking a suggestion after typing part of it
    When I pick "Tokyo" from "City" after typing "to"
    Then the "City" control should hold "Tokyo"
    And the page should see "city" as "Tokyo"
    And the "City" suggestions should be hidden

  Scenario: Suggestions default to every option on the page
    When I pick "Austin" from "City" after typing "au" using the default suggestions
    Then the "City" control should hold "Austin"

  # --- Filling from JSON test data (data.json) ------------------------------------
  # Each control has a key such as "profile.country", naming its value in data.json.

  Scenario Outline: Filling a control from data.json
    When I fill "<control>" from "data.json" given as a <how>
    Then the "<control>" control should hold "<value>"
    And the page should see "<field>" as <seen>

    Examples:
      | control    | how    | value        | field      | seen           |
      | Full name  | loaded | Ada Lovelace | name       | "Ada Lovelace" |
      | Country    | loaded | jp           | country    | "jp"           |
      | Languages  | loaded | js, go       | languages  | ["js", "go"]   |
      | Plan       | loaded | team         | plan       | "team"         |
      | Start date | loaded | 2027-01-15   | start      | "2027-01-15"   |
      | Newsletter | loaded | unchecked    | newsletter | false          |
      | City       | loaded | Wellington   | city       | "Wellington"   |
      | Full name  | Path   | Ada Lovelace | name       | "Ada Lovelace" |
      | Languages  | Path   | js, go       | languages  | ["js", "go"]   |
      | Country    | str    | jp           | country    | "jp"           |
      | Newsletter | str    | unchecked    | newsletter | false          |

  Scenario: Filling every control from the same JSON data
    When I fill every control from "data.json"
    Then the page should see:
      """
      {
        "name": "Ada Lovelace",
        "country": "jp",
        "languages": ["js", "go"],
        "plan": "team",
        "start": "2027-01-15",
        "newsletter": false,
        "city": "Wellington"
      }
      """

  Scenario: A control without a key cannot read JSON data
    When I try to fill a text box without a key from "data.json"
    Then it should fail with ValueError "TextInput has no key"

  Scenario: A key missing from the JSON data is an error
    When I try to fill "Country" from the JSON:
      """
      {"profile": {"name": "Ada Lovelace"}}
      """
    Then it should fail with KeyError "SelectInput found no value for 'profile.country'"

  Scenario: A JSON file that does not exist is an error
    When I try to fill "Full name" from "missing.json"
    Then it should fail with FileNotFoundError

  # --- Default values ---------------------------------------------------------------

  Scenario: Filling with no value enters the input's default
    Given "Full name" has the default "Grace Hopper"
    When I fill "Full name" without a value
    Then the "Full name" control should hold "Grace Hopper"

  Scenario: Filling with no value and no default is an error
    When I try to fill "Full name" without a value
    Then it should fail with ValueError "TextInput was given no value and has no default"
