@policycenter
Feature: Creating a person account in PolicyCenter
  Uses the "login" and "account" test data in data.json. The repository holds
  dummy values: put real ones in your local copy and do not commit them.

  Background:
    Given I am logged in to PolicyCenter with the credentials from "data.json"

  Scenario: Opening the New Account screen
    When I open the New Account screen
    Then I should see the "Enter Account Information" screen

  Scenario: Starting a person account
    Given I have opened the New Account screen
    When I start a new person account
    Then I should see the person account form

  Scenario: Navigating to the person form by clicking buttons
    Given I have opened the New Account screen
    When I click the "Search" button
    And I click the "Create New Account" button
    And I choose "Person" from the menu
    Then I should see the person account form

  Scenario: Creating a person account
    Given I have opened the New Account screen
    When I create a person account with the details from "data.json"
    Then the person account should be created

  Scenario: Creating a person account with generated details
    Given I have opened the New Account screen
    When I create a person account with generated details
    Then the person account should be created

  Scenario: The person form fills in its generated details
    Given I have opened the New Account screen
    And I have started a new person account
    When I fill the person account form with its generated details
    Then the person account form should hold its generated details

  Scenario: The person form keeps the values entered
    Given I have opened the New Account screen
    And I have started a new person account
    When I fill the person account form with:
      | first_name | Test   |
      | last_name  | Person |
    Then the person account form should hold:
      | first_name | Test   |
      | last_name  | Person |
