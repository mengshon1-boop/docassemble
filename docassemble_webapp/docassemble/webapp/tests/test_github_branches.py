# -*- coding: utf-8 -*-
"""
Tests for GitHub branch selector functionality.

These tests verify that the JavaScript code contains the correct logic
for handling GitHub branch selection.

Key behaviors tested:
1. Repository switching: old request canceled, old branches cleared
2. API/network failure: no old branches shown, error displayed
3. Re-authorization: page load triggers refresh
"""

import unittest
import os
from pathlib import Path


class TestJavaScriptCodeVerification(unittest.TestCase):
    """
    Verification tests for JavaScript code logic.
    
    These tests verify that the JavaScript code contains ALL the
    required patterns to implement the correct behavior.
    """

    @classmethod
    def setUpClass(cls):
        """Load JavaScript files once for all tests."""
        base_path = Path(__file__).parent.parent.parent.parent.parent
        cls.js_files = {
            'pullplaygroundpackage': {
                'path': base_path / 'docassemble_webapp' / 'docassemble' / 'webapp' / 'static' / 'app' / 'pullplaygroundpackage.js',
                'select_id': 'github_branch',
                'input_id': 'github_url',
                'error_id': 'github_branch_error',
            },
            'update_package': {
                'path': base_path / 'docassemble_webapp' / 'docassemble' / 'webapp' / 'static' / 'app' / 'update_package.js',
                'select_id': 'gitbranch',
                'input_id': 'giturl',
                'error_id': 'gitbranch_error',
            }
        }
        
        cls.js_content = {}
        for name, info in cls.js_files.items():
            with open(info['path'], 'r', encoding='utf-8') as f:
                cls.js_content[name] = f.read()

    def test_clear_branch_options_function_exists(self):
        """Verify clear_branch_options() function exists with correct logic."""
        for name, content in self.js_content.items():
            with self.subTest(file=name):
                self.assertIn(
                    'function clear_branch_options()',
                    content,
                    f"{name}.js missing clear_branch_options() function"
                )
                self.assertIn(
                    'elem.empty()',
                    content,
                    f"{name}.js clear_branch_options() must empty select"
                )
                self.assertIn(
                    'text("Not applicable")',
                    content,
                    f"{name}.js clear_branch_options() must add 'Not applicable' option"
                )

    def test_show_branch_error_function_exists(self):
        """Verify show_branch_error() function exists."""
        for name, info in self.js_files.items():
            with self.subTest(file=name):
                content = self.js_content[name]
                self.assertIn(
                    'function show_branch_error',
                    content,
                    f"{name}.js missing show_branch_error() function"
                )
                self.assertIn(
                    '.text(message).show()',
                    content,
                    f"{name}.js show_branch_error() must set text and show"
                )

    def test_hide_branch_error_function_exists(self):
        """Verify hide_branch_error() function exists."""
        for name, content in self.js_content.items():
            with self.subTest(file=name):
                self.assertIn(
                    'function hide_branch_error()',
                    content,
                    f"{name}.js missing hide_branch_error() function"
                )

    def test_request_tracking_variable_exists(self):
        """Verify current_branch_request variable exists."""
        for name, content in self.js_content.items():
            with self.subTest(file=name):
                self.assertIn(
                    'var current_branch_request = null',
                    content,
                    f"{name}.js missing current_branch_request variable"
                )

    def test_get_branches_aborts_pending_request(self):
        """Verify get_branches() aborts pending request before starting new one."""
        for name, content in self.js_content.items():
            with self.subTest(file=name):
                self.assertIn(
                    'if (current_branch_request)',
                    content,
                    f"{name}.js missing check for pending request"
                )
                self.assertIn(
                    'current_branch_request.abort()',
                    content,
                    f"{name}.js missing abort() call"
                )
                self.assertIn(
                    'current_branch_request = null',
                    content,
                    f"{name}.js missing null assignment after abort"
                )

    def test_ajax_call_stores_request_reference(self):
        """Verify AJAX call stores reference in current_branch_request."""
        for name, content in self.js_content.items():
            with self.subTest(file=name):
                self.assertIn(
                    'current_branch_request = $.get(',
                    content,
                    f"{name}.js must store AJAX request in current_branch_request"
                )

    def test_loading_state_displayed(self):
        """Verify loading state is displayed."""
        for name, content in self.js_content.items():
            with self.subTest(file=name):
                self.assertIn(
                    '"Loading branches..."',
                    content,
                    f"{name}.js missing loading state"
                )

    def test_empty_branches_handling(self):
        """Verify empty branches case is handled."""
        for name, content in self.js_content.items():
            with self.subTest(file=name):
                self.assertIn(
                    '"No branches found"',
                    content,
                    f"{name}.js missing empty branches text"
                )

    def test_change_event_bound_to_input(self):
        """Verify change event is bound to GitHub URL input."""
        for name, info in self.js_files.items():
            with self.subTest(file=name):
                content = self.js_content[name]
                input_id = info['input_id']
                self.assertIn(
                    f'$("#{input_id}").on("change"',
                    content,
                    f"{name}.js must bind change event to #{input_id}"
                )

    def test_get_branches_called_on_page_load(self):
        """Verify get_branches() is called on page load."""
        for name, content in self.js_content.items():
            with self.subTest(file=name):
                self.assertIn(
                    'document.addEventListener("DOMContentLoaded"',
                    content,
                    f"{name}.js missing DOMContentLoaded listener"
                )
                self.assertIn(
                    '$(document).ready(',
                    content,
                    f"{name}.js missing $(document).ready()"
                )


class TestCriticalBehaviorVerification(unittest.TestCase):
    """
    Tests that verify the critical behavior requirements are met.
    
    These tests verify the EXECUTION ORDER and PRESENCE of key logic.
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

    def test_scenario_1_switching_repositories(self):
        """
        SCENARIO 1: Switching repositories
        
        REQUIRED BEHAVIOR:
        - Any pending AJAX request is CANCELED before new request
        - Old branch options are CLEARED IMMEDIATELY at start of get_branches()
        - clear_branch_options() is called BEFORE $.get()
        - abort() is called BEFORE $.get()
        """
        for name, content in self.js_content.items():
            with self.subTest(file=name):
                get_branches_start = content.find('function get_branches()')
                self.assertNotEqual(get_branches_start, -1, f"{name}.js missing get_branches() function")
                
                first_abort = content.find('current_branch_request.abort()', get_branches_start)
                first_clear = content.find('clear_branch_options()', get_branches_start)
                first_hide = content.find('hide_branch_error()', get_branches_start)
                first_ajax = content.find('current_branch_request = $.get(', get_branches_start)
                
                self.assertNotEqual(first_abort, -1, f"{name}.js missing abort() in get_branches()")
                self.assertNotEqual(first_clear, -1, f"{name}.js missing clear_branch_options() in get_branches()")
                self.assertNotEqual(first_hide, -1, f"{name}.js missing hide_branch_error() in get_branches()")
                self.assertNotEqual(first_ajax, -1, f"{name}.js missing $.get() in get_branches()")
                
                self.assertLess(
                    first_abort, first_ajax,
                    f"{name}.js: abort() must be called BEFORE $.get()"
                )
                self.assertLess(
                    first_clear, first_ajax,
                    f"{name}.js: clear_branch_options() must be called BEFORE $.get()"
                )
                self.assertLess(
                    first_hide, first_ajax,
                    f"{name}.js: hide_branch_error() must be called BEFORE $.get()"
                )

    def test_scenario_2_api_network_failure(self):
        """
        SCENARIO 2: API failure or network failure
        
        REQUIRED BEHAVIOR:
        - Two types of failure must be handled:
          a) Network failure (.fail() handler)
          b) API-level failure (data.success === false)
        
        For Network failure (.fail()):
        - Must check if textStatus === "abort" and return early
        - After abort check, must call clear_branch_options()
        - After abort check, must call show_branch_error()
        
        For API-level failure (data.success === false):
        - Must have else clause for if (data.success)
        - Must call show_branch_error() in else clause
        - Must use data.reason for error message
        
        For .done() handler:
        - Must call clear_branch_options() at START of .done()
        """
        for name, content in self.js_content.items():
            with self.subTest(file=name):
                done_start = content.find('.done(function (data)')
                fail_start = content.find('.fail(function (jqXHR, textStatus, errorThrown)')
                
                self.assertNotEqual(done_start, -1, f"{name}.js missing .done() handler")
                self.assertNotEqual(fail_start, -1, f"{name}.js missing .fail() handler")
                
                clear_in_done = content.find('clear_branch_options()', done_start, fail_start)
                self.assertNotEqual(
                    clear_in_done, -1,
                    f"{name}.js .done() must call clear_branch_options()"
                )
                self.assertLess(
                    clear_in_done, fail_start,
                    f"{name}.js clear_branch_options() in .done() must be before .fail()"
                )
                
                data_success_check = content.find('if (data.success)', done_start, fail_start)
                self.assertNotEqual(
                    data_success_check, -1,
                    f"{name}.js .done() must check if (data.success)"
                )
                
                data_reason_in_else = content.find('data.reason', data_success_check, fail_start)
                self.assertNotEqual(
                    data_reason_in_else, -1,
                    f"{name}.js must use data.reason in error handling"
                )
                
                show_error_in_else = content.find('show_branch_error(', data_success_check, fail_start)
                self.assertNotEqual(
                    show_error_in_else, -1,
                    f"{name}.js else clause for data.success must call show_branch_error()"
                )
                
                abort_check_in_fail = content.find('if (textStatus === "abort")', fail_start)
                self.assertNotEqual(
                    abort_check_in_fail, -1,
                    f"{name}.js .fail() must check for abort status"
                )
                
                return_in_abort = content.find('return;', abort_check_in_fail, abort_check_in_fail + 200)
                self.assertNotEqual(
                    return_in_abort, -1,
                    f"{name}.js .fail() must return early on abort"
                )
                
                clear_in_fail = content.find('clear_branch_options()', abort_check_in_fail)
                self.assertNotEqual(
                    clear_in_fail, -1,
                    f"{name}.js .fail() must call clear_branch_options() after abort check"
                )
                self.assertGreater(
                    clear_in_fail, return_in_abort,
                    f"{name}.js .fail() clear_branch_options() must be AFTER abort return"
                )
                
                show_error_in_fail = content.find('show_branch_error(', abort_check_in_fail)
                self.assertNotEqual(
                    show_error_in_fail, -1,
                    f"{name}.js .fail() must call show_branch_error() after abort check"
                )
                self.assertGreater(
                    show_error_in_fail, return_in_abort,
                    f"{name}.js .fail() show_branch_error() must be AFTER abort return"
                )

    def test_scenario_3_reauthorization_refresh(self):
        """
        SCENARIO 3: Re-authorization or page refresh
        
        REQUIRED BEHAVIOR:
        - get_branches() called in $(document).ready()
        - At start of get_branches():
          - Check for pending request and abort if exists
          - Call clear_branch_options()
          - Call hide_branch_error()
        - This ensures old state is not reused
        """
        for name, content in self.js_content.items():
            with self.subTest(file=name):
                ready_start = content.find('$(document).ready(')
                self.assertNotEqual(ready_start, -1, f"{name}.js missing $(document).ready()")
                
                get_branches_in_ready = content.find('get_branches()', ready_start)
                self.assertNotEqual(
                    get_branches_in_ready, -1,
                    f"{name}.js must call get_branches() in $(document).ready()"
                )
                
                get_branches_start = content.find('function get_branches()')
                first_abort = content.find('current_branch_request.abort()', get_branches_start)
                first_clear = content.find('clear_branch_options()', get_branches_start)
                first_hide = content.find('hide_branch_error()', get_branches_start)
                first_ajax = content.find('current_branch_request = $.get(', get_branches_start)
                
                self.assertLess(
                    first_abort, first_ajax,
                    f"{name}.js get_branches() abort check must be before AJAX call"
                )
                self.assertLess(
                    first_clear, first_ajax,
                    f"{name}.js get_branches() clear_branch_options() must be before AJAX call"
                )
                self.assertLess(
                    first_hide, first_ajax,
                    f"{name}.js get_branches() hide_branch_error() must be before AJAX call"
                )


def run_tests():
    """Run the tests and output results."""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    suite.addTests(loader.loadTestsFromTestCase(TestJavaScriptCodeVerification))
    suite.addTests(loader.loadTestsFromTestCase(TestCriticalBehaviorVerification))
    
    runner = unittest.TextTestRunner(verbosity=2)
    return runner.run(suite)


if __name__ == '__main__':
    result = run_tests()
    exit(0 if result.wasSuccessful() else 1)
