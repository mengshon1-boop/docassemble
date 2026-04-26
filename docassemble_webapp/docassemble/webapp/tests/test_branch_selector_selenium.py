# -*- coding: utf-8 -*-
"""
Selenium-based integration tests for GitHub Branch Selector.

These tests verify the ACTUAL behavior of the branch selector JavaScript code:
1. Switching repositories: old request aborted, old branches cleared
2. API failure: old branches NOT shown, error message displayed
3. Network failure: old branches NOT shown, error message displayed

Requirements:
- Chrome browser
- selenium
- webdriver_manager
- flask
"""

import unittest
import threading
import time
import os
from pathlib import Path
from unittest.mock import patch

try:
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.chrome.service import Service as ChromeService
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver import Chrome
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False

try:
    from webdriver_manager.chrome import ChromeDriverManager
    WEBDRIVER_MANAGER_AVAILABLE = True
except ImportError:
    WEBDRIVER_MANAGER_AVAILABLE = False

try:
    from flask import Flask
    FLASK_AVAILABLE = True
except ImportError:
    FLASK_AVAILABLE = False

from .mock_api_server import MockApiServer


class TestBranchSelectorSelenium(unittest.TestCase):
    """
    Selenium-based tests for the branch selector.
    
    These tests use a real browser to verify actual behavior.
    """

    @classmethod
    def setUpClass(cls):
        if not FLASK_AVAILABLE:
            raise unittest.SkipTest("Flask not available")
        if not SELENIUM_AVAILABLE:
            raise unittest.SkipTest("Selenium not available")
        
        cls.mock_server = MockApiServer(port=58765)
        cls.mock_server.start()
        
        test_html_path = Path(__file__).parent / 'test_branch_selector.html'
        cls.test_page_url = f"file://{test_html_path.absolute()}"
        
        options = Options()
        options.add_argument("--headless")
        options.add_argument("--window-size=1024,768")
        
        if WEBDRIVER_MANAGER_AVAILABLE:
            cls.driver = Chrome(
                service=ChromeService(ChromeDriverManager().install()),
                options=options
            )
        else:
            cls.driver = Chrome(options=options)
        
        cls.wait = WebDriverWait(cls.driver, 10)

    @classmethod
    def tearDownClass(cls):
        if hasattr(cls, 'driver'):
            cls.driver.quit()
        if hasattr(cls, 'mock_server'):
            cls.mock_server.stop()

    def setUp(self):
        import requests
        requests.get(f"{self.mock_server.base_url}/mock/reset")
        self.driver.get(self.test_page_url)
        self.wait.until(
            EC.presence_of_element_located((By.ID, "github_url"))
        )
        time.sleep(0.2)

    def _get_branch_options(self):
        """Get all visible branch option texts."""
        select = self.driver.find_element(By.ID, "github_branch")
        options = select.find_elements(By.TAG_NAME, "option")
        return [opt.text for opt in options]

    def _get_error_message(self):
        """Get the error message text if visible."""
        try:
            error_div = self.driver.find_element(By.ID, "github_branch_error")
            if error_div.is_displayed():
                return error_div.text
        except Exception:
            pass
        return None

    def _set_github_url(self, url):
        """Set the GitHub URL input and trigger change event."""
        url_input = self.driver.find_element(By.ID, "github_url")
        url_input.clear()
        url_input.send_keys(url)
        self.driver.execute_script(
            'document.getElementById("github_url").dispatchEvent(new Event("change"));'
        )

    def _configure_mock(self, delay=0, should_fail=False, reason="Mock failure"):
        """Configure the mock API server."""
        import requests
        params = {'delay': delay, 'fail': str(should_fail).lower(), 'reason': reason}
        requests.get(f"{self.mock_server.base_url}/mock/config", params=params)

    def _update_api_endpoint(self):
        """Update the test page to use our mock API endpoint."""
        self.driver.execute_script(f"""
            setTestConfig({{
                daGetGitBranches: '{self.mock_server.api_url}'
            }});
        """)
        time.sleep(0.1)

    def test_01_successful_branch_load(self):
        """
        Test: Successful branch loading works correctly.
        
        Expected:
        - After entering a valid URL, branches are loaded
        - Select shows the branch names
        - No error message is shown
        """
        self._update_api_endpoint()
        self._configure_mock(delay=0.1, should_fail=False)
        
        self._set_github_url("https://github.com/user/repo1")
        
        time.sleep(0.5)
        
        options = self._get_branch_options()
        
        self.assertIn("main", options, "Should contain 'main' branch")
        self.assertIn("feature1", options, "Should contain 'feature1' branch")
        self.assertIn("develop", options, "Should contain 'develop' branch")
        
        error = self._get_error_message()
        self.assertIsNone(error, "Should not show error on success")

    def test_02_switching_repositories_clears_old_branches(self):
        """
        Test: Switching repositories clears old branches immediately.
        
        Expected:
        1. Load repo1, see repo1's branches
        2. Start loading repo2 with DELAYED response
        3. Before repo2 response arrives, check that old branches are cleared
        4. After response, see repo2's branches (not repo1's)
        
        This tests the race condition prevention.
        """
        self._update_api_endpoint()
        
        self._configure_mock(delay=0.1, should_fail=False)
        self._set_github_url("https://github.com/user/repo1")
        time.sleep(0.5)
        
        options = self._get_branch_options()
        self.assertIn("main", options, "First repo should load")
        self.assertIn("develop", options, "First repo should have develop branch")
        
        self._configure_mock(delay=1.0, should_fail=False)
        
        self._set_github_url("https://github.com/user/repo2")
        time.sleep(0.2)
        
        options_during_load = self._get_branch_options()
        
        self.assertEqual(
            len(options_during_load), 1,
            "During loading, should only have 1 option (Loading... or Not applicable)"
        )
        if options_during_load[0] != "Loading branches...":
            self.assertEqual(
                options_during_load[0], "Not applicable",
                "Options should be cleared during loading"
            )
        
        self._configure_mock(delay=0, should_fail=False)
        
        time.sleep(1.5)
        
        final_options = self._get_branch_options()
        
        self.assertIn("master", final_options, "Should show repo2's 'master' branch")
        self.assertIn("feature2", final_options, "Should show repo2's 'feature2' branch")
        self.assertNotIn("develop", final_options, "Should NOT show repo1's 'develop' branch")

    def test_03_api_failure_does_not_reuse_old_branches(self):
        """
        Test: API-level failure (success: false) does not reuse old branches.
        
        Expected:
        1. First load a repo successfully (see its branches)
        2. Then load a URL that returns API failure
        3. Old branches should NOT be visible
        4. Error message should be displayed
        """
        self._update_api_endpoint()
        
        self._configure_mock(delay=0.1, should_fail=False)
        self._set_github_url("https://github.com/user/repo1")
        time.sleep(0.5)
        
        options = self._get_branch_options()
        self.assertIn("main", options, "First load should succeed")
        
        self._configure_mock(
            delay=0.1, 
            should_fail=True, 
            reason="GitHub API request failed: 404 Not Found"
        )
        
        self._set_github_url("https://github.com/user/invalid-repo")
        time.sleep(0.5)
        
        options_after_failure = self._get_branch_options()
        
        self.assertEqual(
            len(options_after_failure), 1,
            "After failure, should only have 'Not applicable' option"
        )
        self.assertEqual(
            options_after_failure[0], "Not applicable",
            "Should show 'Not applicable' after failure"
        )
        
        self.assertNotIn("main", options_after_failure, "Old branches should NOT be visible")
        self.assertNotIn("develop", options_after_failure, "Old branches should NOT be visible")
        
        error = self._get_error_message()
        self.assertIsNotNone(error, "Error message should be displayed")
        self.assertIn("404", error, "Error should contain failure reason")

    def test_04_network_failure_handling(self):
        """
        Test: Network failure handling.
        
        Expected:
        1. Configure mock to simulate network issue (or use invalid endpoint)
        2. Attempt to load branches
        3. Old branches should be cleared
        4. Error message should be displayed
        """
        self._update_api_endpoint()
        
        self._configure_mock(delay=0.1, should_fail=False)
        self._set_github_url("https://github.com/user/repo1")
        time.sleep(0.5)
        
        options = self._get_branch_options()
        self.assertIn("main", options, "First load should succeed")
        
        self.driver.execute_script("""
            setTestConfig({
                daGetGitBranches: 'http://localhost:9999/nonexistent-endpoint'
            });
        """)
        time.sleep(0.1)
        
        self._set_github_url("https://github.com/user/another-repo")
        time.sleep(1.0)
        
        options_after_failure = self._get_branch_options()
        
        self.assertEqual(
            len(options_after_failure), 1,
            "After network failure, should only have 'Not applicable' option"
        )
        
        self.assertNotIn("main", options_after_failure, "Old branches should NOT be visible")
        
        error = self._get_error_message()
        self.assertIsNotNone(error, "Error message should be displayed after network failure")

    def test_05_rapid_switching_aborts_old_requests(self):
        """
        Test: Rapid URL switching aborts old requests.
        
        This tests the race condition prevention mechanism.
        
        Expected:
        1. Start loading repo1 with LONG delay
        2. Immediately switch to repo2 with SHORT delay
        3. Repo2 should load first
        4. When repo1's delayed response finally arrives, it should be ignored
           (because the request was aborted)
        5. Final branches should be repo2's, not repo1's
        """
        self._update_api_endpoint()
        
        self._configure_mock(delay=2.0, should_fail=False)
        
        self._set_github_url("https://github.com/user/repo1")
        time.sleep(0.1)
        
        self._configure_mock(delay=0.1, should_fail=False)
        
        self._set_github_url("https://github.com/user/repo2")
        time.sleep(0.5)
        
        options_after_repo2 = self._get_branch_options()
        self.assertIn("master", options_after_repo2, "Repo2 should have loaded")
        
        time.sleep(2.0)
        
        final_options = self._get_branch_options()
        
        self.assertIn("master", final_options, "Should still show repo2's branches")
        self.assertIn("feature2", final_options, "Should still show repo2's branches")
        self.assertNotIn("develop", final_options, "Should NOT show repo1's delayed branches")

    def test_06_empty_url_clears_branches(self):
        """
        Test: Empty URL clears branches.
        
        Expected:
        1. Load a repo successfully
        2. Clear the URL input
        3. Branches should be cleared
        """
        self._update_api_endpoint()
        
        self._configure_mock(delay=0.1, should_fail=False)
        self._set_github_url("https://github.com/user/repo1")
        time.sleep(0.5)
        
        options = self._get_branch_options()
        self.assertIn("main", options, "Should have loaded branches")
        
        self._set_github_url("")
        time.sleep(0.2)
        
        options_after_clear = self._get_branch_options()
        self.assertEqual(
            len(options_after_clear), 1,
            "After clearing URL, should only have 'Not applicable'"
        )
        self.assertEqual(
            options_after_clear[0], "Not applicable",
            "Should show 'Not applicable' when URL is empty"
        )


class TestBranchSelectorLogic(unittest.TestCase):
    """
    Unit tests for the branch selector logic without browser.
    
    These tests verify the JavaScript code structure and key patterns,
    but don't require Selenium.
    """

    @classmethod
    def setUpClass(cls):
        base_path = Path(__file__).parent.parent.parent.parent.parent
        
        cls.js_files = {
            'pullplaygroundpackage': base_path / 'docassemble_webapp' / 'docassemble' / 'webapp' / 'static' / 'app' / 'pullplaygroundpackage.js',
            'update_package': base_path / 'docassemble_webapp' / 'docassemble' / 'webapp' / 'static' / 'app' / 'update_package.js',
        }
        
        cls.js_content = {}
        for name, path in cls.js_files.items():
            with open(path, 'r', encoding='utf-8') as f:
                cls.js_content[name] = f.read()

    def test_request_tracking_variable_exists(self):
        """Verify current_branch_request variable exists for abort mechanism."""
        for name, content in self.js_content.items():
            with self.subTest(file=name):
                self.assertIn(
                    'var current_branch_request = null',
                    content,
                    f"{name}.js should have current_branch_request variable"
                )

    def test_abort_logic_in_get_branches(self):
        """Verify abort logic is present at the start of get_branches()."""
        for name, content in self.js_content.items():
            with self.subTest(file=name):
                get_branches_start = content.find('function get_branches()')
                self.assertNotEqual(get_branches_start, -1)
                
                abort_check = content.find('if (current_branch_request)', get_branches_start)
                abort_call = content.find('current_branch_request.abort()', get_branches_start)
                ajax_call = content.find('current_branch_request = $.get(', get_branches_start)
                
                self.assertNotEqual(abort_check, -1, "Should check for pending request")
                self.assertNotEqual(abort_call, -1, "Should call abort() on pending request")
                self.assertNotEqual(ajax_call, -1, "Should make AJAX call")
                
                self.assertLess(abort_check, ajax_call, "abort check should be before AJAX call")
                self.assertLess(abort_call, ajax_call, "abort() should be before AJAX call")

    def test_clear_branch_options_called_before_ajax(self):
        """Verify clear_branch_options() is called BEFORE AJAX request."""
        for name, content in self.js_content.items():
            with self.subTest(file=name):
                get_branches_start = content.find('function get_branches()')
                clear_call = content.find('clear_branch_options()', get_branches_start)
                ajax_call = content.find('current_branch_request = $.get(', get_branches_start)
                
                self.assertNotEqual(clear_call, -1, "Should call clear_branch_options()")
                self.assertLess(
                    clear_call, ajax_call,
                    "clear_branch_options() should be called BEFORE AJAX request"
                )

    def test_fail_handler_clears_options_after_abort_check(self):
        """Verify .fail() handler clears options AFTER abort check."""
        for name, content in self.js_content.items():
            with self.subTest(file=name):
                fail_start = content.find('.fail(function')
                self.assertNotEqual(fail_start, -1)
                
                abort_check = content.find('if (textStatus === "abort")', fail_start)
                return_stmt = content.find('return;', abort_check)
                clear_call = content.find('clear_branch_options()', fail_start)
                show_error = content.find('show_branch_error(', fail_start)
                
                self.assertNotEqual(abort_check, -1, "Should check for abort status")
                self.assertNotEqual(return_stmt, -1, "Should return on abort")
                self.assertNotEqual(clear_call, -1, "Should call clear_branch_options()")
                self.assertNotEqual(show_error, -1, "Should call show_branch_error()")
                
                self.assertGreater(
                    clear_call, return_stmt,
                    "clear_branch_options() should be AFTER abort return"
                )
                self.assertGreater(
                    show_error, return_stmt,
                    "show_branch_error() should be AFTER abort return"
                )

    def test_api_error_handling_in_done(self):
        """Verify .done() handler handles data.success === false case."""
        for name, content in self.js_content.items():
            with self.subTest(file=name):
                done_start = content.find('.done(function')
                self.assertNotEqual(done_start, -1)
                
                success_check = content.find('if (data.success)', done_start)
                self.assertNotEqual(success_check, -1, "Should check data.success")
                
                fail_end = content.find('.fail(function', done_start)
                if fail_end == -1:
                    fail_end = len(content)
                
                success_check_end = content.find('else', success_check, fail_end)
                self.assertNotEqual(
                    success_check_end, -1,
                    "Should have else clause for data.success === false"
                )
                
                data_reason = content.find('data.reason', success_check_end, fail_end)
                self.assertNotEqual(
                    data_reason, -1,
                    "Should use data.reason in error message"
                )
                
                show_error = content.find('show_branch_error(', success_check_end, fail_end)
                self.assertNotEqual(
                    show_error, -1,
                    "Should call show_branch_error() for API failure"
                )


def run_all_tests():
    """Run all available tests."""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    suite.addTests(loader.loadTestsFromTestCase(TestBranchSelectorLogic))
    
    if FLASK_AVAILABLE and SELENIUM_AVAILABLE:
        suite.addTests(loader.loadTestsFromTestCase(TestBranchSelectorSelenium))
    
    runner = unittest.TextTestRunner(verbosity=2)
    return runner.run(suite)


if __name__ == '__main__':
    print("=" * 60)
    print("Testing GitHub Branch Selector")
    print("=" * 60)
    
    print("\nAvailable dependencies:")
    print(f"  Flask: {FLASK_AVAILABLE}")
    print(f"  Selenium: {SELENIUM_AVAILABLE}")
    print(f"  WebDriver Manager: {WEBDRIVER_MANAGER_AVAILABLE}")
    
    if not FLASK_AVAILABLE:
        print("\nWARNING: Flask not available. Mock server tests will be skipped.")
        print("  Install with: pip install flask")
    
    if not SELENIUM_AVAILABLE:
        print("\nWARNING: Selenium not available. Browser tests will be skipped.")
        print("  Install with: pip install selenium")
    
    if not WEBDRIVER_MANAGER_AVAILABLE and SELENIUM_AVAILABLE:
        print("\nWARNING: webdriver_manager not available.")
        print("  ChromeDriver must be in PATH manually.")
        print("  Install with: pip install webdriver-manager")
    
    print("\n" + "=" * 60)
    print("Running tests...")
    print("=" * 60)
    
    result = run_all_tests()
    
    print("\n" + "=" * 60)
    print(f"Test Results: {len(result.failures)} failures, {len(result.errors)} errors")
    print("=" * 60)
    
    exit(0 if result.wasSuccessful() else 1)
