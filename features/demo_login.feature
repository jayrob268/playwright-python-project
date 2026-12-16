@demo
Feature: Signing in to the demo app
  As a user of the todo app
  I want to sign in and out
  So that only I can manage my todos

  Background:
    Given I am on the sign-in page

  Scenario: The page has the app's title
    Then the page title should be "Demo Todo App"

  Scenario: Signing in with valid credentials
    When I sign in as "demo" with password "password"
    Then I should see the todo list
    And I should be greeted as "demo"
    And the sign-in form should be hidden

  Scenario Outline: Signing in with invalid credentials
    When I sign in as "<username>" with password "<password>"
    Then I should see the error "Invalid username or password"
    And I should still be on the sign-in page

    Examples:
      | username | password |
      | demo     | wrong    |
      | nobody   | password |
      |          |          |

  Scenario: Signing out
    Given I am signed in as "demo"
    When I sign out
    Then I should be on the sign-in page
    And the username field should be empty

  Scenario: Signing out by clicking the button by its label
    Given I am signed in as "demo"
    When I click the "Sign out" button
    Then I should be on the sign-in page

  Scenario: Clicking a button that is not on the page fails
    Given Playwright assertions time out after 1000 ms
    When I try to click the "Delete account" button
    Then it should fail with AssertionError
