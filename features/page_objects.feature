@demo
Feature: Page objects, forms and actions
  The classes built on the abstract base classes drive the demo app correctly.

  Scenario: Opening a page waits until it has loaded
    When I open the sign-in page object
    Then the sign-in heading should be visible
    And the page title should be "Demo Todo App"

  Scenario: Filling, reading and clearing the sign-in form
    Given I am on the sign-in page
    When I fill the sign-in form with:
      | username | demo   |
      | password | secret |
    Then the sign-in form should hold:
      | username | demo   |
      | password | secret |
    When I clear the sign-in form
    Then the sign-in form should hold:
      | username |  |
      | password |  |

  Scenario: Signing in with credentials from data.json
    Given I am on the sign-in page
    When I fill the sign-in inputs from "data.json"
    And I submit the sign-in form
    Then I should see the todo list

  Scenario: Filling a field the form does not have is an error
    Given I am on the sign-in page
    When I try to fill the sign-in form field "email" with "demo@example.com"
    Then it should fail with KeyError "LoginForm has no field 'email'"

  Scenario: The login action returns the todo page
    Given I am on the sign-in page
    When I run the login action as "demo" with password "password"
    Then the action should return the todo page
    And I should see the todo list

  Scenario: The login action's check fails with bad credentials
    Given Playwright assertions time out after 1000 ms
    And I am on the sign-in page
    When I run the login action as "demo" with password "wrong"
    Then it should fail with AssertionError

  Scenario: The add-todos action
    Given I am signed in as "demo"
    When I run the add-todos action with:
      | Buy milk    |
      | Write tests |
    Then the counter should read "2 items left"

  Scenario: A todo's checkbox input
    Given I am signed in as "demo"
    And I have added the todo "Buy milk"
    When I set the "Buy milk" checkbox to checked
    Then the "Buy milk" checkbox should be checked
    When I clear the "Buy milk" checkbox
    Then the "Buy milk" checkbox should be unchecked

  Scenario: Page objects share one Faker, which their forms use
    Given I am signed in as "demo"
    Then the todo page and its form should share the page objects' Faker
