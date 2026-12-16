@demo
Feature: Managing todos
  As a signed-in user
  I want to add, complete and delete todos
  So that I can keep track of my work

  Background:
    Given I am signed in as "demo"

  Scenario: The new todo box has focus after signing in
    Then the new todo box should have focus

  Scenario: Adding todos
    When I add the todos:
      | Buy milk    |
      | Write tests |
    Then the todo list should contain:
      | Buy milk    |
      | Write tests |
    And the counter should read "2 items left"
    And the new todo box should be empty

  Scenario: Blank todos are ignored
    When I add the todo "   "
    Then the todo list should be empty

  Scenario: Completing a todo
    Given I have added the todos:
      | Buy milk    |
      | Write tests |
    When I complete "Buy milk"
    Then "Buy milk" should be marked as done
    And the counter should read "1 item left"

  Scenario: Deleting a todo
    Given I have added the todos:
      | Buy milk    |
      | Write tests |
    When I delete "Buy milk"
    Then the todo list should contain:
      | Write tests |
    And the counter should read "1 item left"

  Scenario: Adding a todo with the Add button
    When I type "Buy milk" into the new todo box
    And I click the "Add" button
    Then the todo list should contain:
      | Buy milk |

  Scenario: Adding a todo with generated text
    When I add a todo with generated text
    Then the todo list should contain the generated todo
