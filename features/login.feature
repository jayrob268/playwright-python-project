@policycenter
Feature: Logging in to PolicyCenter
  Runs against the PolicyCenter environment set as base_url in pyproject.toml,
  with the credentials under "login" in data.json. Both are dummy values in the
  repository: put real ones in your local copy and do not commit them.

  Background:
    Given I am on the PolicyCenter login page

  Scenario: The login page shows the login form
    Then I should see the username and password boxes

  Scenario: Logging in with valid credentials
    When I log in with the credentials from "data.json"
    Then I should be logged in to PolicyCenter

  Scenario: Logging in with wrong credentials
    When I log in as "not-a-user" with password "wrong-password"
    Then I should not be logged in to PolicyCenter
