@demo
Feature: Serving the demo app over HTTP
  Checked with Playwright's API client, without a browser.

  Scenario: The home page is served as HTML
    When I request "/"
    Then the response status should be 200
    And the "content-type" header should contain "text/html"
    And the response body should contain "<title>Demo Todo App</title>"

  Scenario: Unknown pages return 404
    When I request "/does-not-exist"
    Then the response status should be 404
