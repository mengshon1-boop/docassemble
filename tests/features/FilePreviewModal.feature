Feature: File Upload Preview Modal Tests
  In order to verify the file upload preview modal works correctly
  I want to test the close button, Esc key, and state cleanup functionality

  Background:
    Given I am using the server "http://localhost"
    And I start the interview "docassemble.base:data/questions/examples/file.yml"

  Scenario: Test preview modal close button
    Then I should see the phrase "Please upload a file"
    And I upload the file "../testfile.png"
    And I wait 2 seconds
    And I click the zoom button to open preview
    And I wait 1 second
    Then the preview modal should be visible
    When I click the preview close button
    And I wait 1 second
    Then the preview modal should be hidden
    And the preview content should be cleared

  Scenario: Test preview modal Esc key close
    Then I should see the phrase "Please upload a file"
    And I upload the file "../testfile.png"
    And I wait 2 seconds
    And I click the zoom button to open preview
    And I wait 1 second
    Then the preview modal should be visible
    When I press the Esc key
    And I wait 1 second
    Then the preview modal should be hidden
    And the preview content should be cleared

  Scenario: Test preview modal state cleanup after close
    Then I should see the phrase "Please upload a file"
    And I upload the file "../testfile.png"
    And I wait 2 seconds
    And I click the zoom button to open preview
    And I wait 1 second
    And I capture the preview content as "first_preview"
    When I click the preview close button
    And I wait 1 second
    And I upload the file "../testfile2.png"
    And I wait 2 seconds
    And I click the zoom button for the second file
    And I wait 1 second
    Then the current preview content should be different from "first_preview"
    And the preview should not contain "testfile.png"
