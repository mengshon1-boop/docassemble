Feature: File Upload Preview Modal Tests
  In order to verify the file upload preview modal close logic is fixed
  I want to test that all close methods work and state is properly cleaned up

  Background:
    Given I am using the server "http://localhost"
    And I start the interview "docassemble.base:data/questions/examples/file.yml"
    And I should see the phrase "Please upload a file"

  Scenario: Close button click should hide modal and clean up state
    Given I upload the test file "testfile.png"
    And the file preview thumbnail is visible
    When I click the zoom button to open preview
    Then the preview modal should be visible
    And the preview should contain "testfile.png"
    When I click the preview close button
    Then the preview modal should be hidden
    And the preview state should be fully cleared

  Scenario: Esc key should hide modal and trigger same cleanup logic
    Given I upload the test file "testfile.png"
    And the file preview thumbnail is visible
    When I click the zoom button to open preview
    Then the preview modal should be visible
    And the preview should contain "testfile.png"
    When I press the Esc key
    Then the preview modal should be hidden
    And the preview state should be fully cleared

  Scenario: Clicking backdrop should hide modal and trigger same cleanup logic
    Given I upload the test file "testfile.png"
    And the file preview thumbnail is visible
    When I click the zoom button to open preview
    Then the preview modal should be visible
    And the preview should contain "testfile.png"
    When I click outside the modal (on backdrop)
    Then the preview modal should be hidden
    And the preview state should be fully cleared

  Scenario: Reopening preview should not show old content
    Given I upload the test file "testfile.png"
    And the file preview thumbnail is visible
    When I click the zoom button to open preview
    Then the preview should contain "testfile.png"
    And I capture the first preview content
    When I click the preview close button
    Then the preview state should be fully cleared
    And I upload the test file "testfile2.png"
    And the second file preview thumbnail is visible
    When I click the zoom button for the second file
    Then the preview should contain "testfile2.png"
    And the preview should NOT contain "testfile.png"
    And the current preview should be different from the first preview

  Scenario: All close methods should trigger the same cleanup logic
    Given I upload the test file "testfile.png"
    And the file preview thumbnail is visible
    When I click the zoom button to open preview
    Then the preview modal should be visible
    And the preview should contain "testfile.png"
    When I click the preview close button
    Then the preview modal should be hidden
    And the preview body should be empty
    And the preview caption should be empty
    And the preview size should be empty
    And the file-thumb-loading class should not be present
    And the modal previewId data should be cleared
    And the modal angle data should be cleared
    And the rotatable class should be removed
    And the file-zoom-fullscreen class should be removed
