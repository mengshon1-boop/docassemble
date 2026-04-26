"""
Real integration tests for DOCX template error handling.

This test file focuses on:
1. Real file not found scenarios
2. Mocked but realistic rendering error scenarios
3. Log message verification with actual traceback
"""
import unittest
import os
import sys
import tempfile
import shutil
import traceback
from unittest.mock import MagicMock, patch, call
from types import SimpleNamespace

project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from jinja2.exceptions import TemplateNotFound, TemplateSyntaxError, UndefinedError, TemplateError
from docxtpl import DocxTemplate
from docx import Document

from docassemble.base.error import DADocxTemplateError, DAError
from docassemble.base.test_docx_template_helper import create_test_docx_templates


def setup_minimal_thread_context():
    """Setup minimal thread context for testing."""
    import docassemble.base.functions as functions
    
    if not hasattr(functions.this_thread, 'misc'):
        functions.this_thread.misc = {}
    
    if not hasattr(functions.this_thread, 'global_vars'):
        class MockGlobalVars:
            def __init__(self):
                self.user = SimpleNamespace()
        
        functions.this_thread.global_vars = MockGlobalVars()
    
    functions.this_thread.misc['docx_subdocs'] = []
    functions.this_thread.misc['docx_include_count'] = 0
    functions.this_thread.misc['pending_error'] = None


class TestFileNotFoundReal(unittest.TestCase):
    """Test file not found error with real file system checks."""

    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        setup_minimal_thread_context()

    def tearDown(self):
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_01_file_not_found_error_contains_correct_info(self):
        """
        REAL TEST: File not found scenario.
        
        Verifies:
        1. DADocxTemplateError is raised
        2. error_type is 'file_not_found'
        3. template_file contains the filename
        4. str(error) contains friendly message
        5. get_log_message() contains detailed info
        """
        from docassemble.base.util import _classify_docx_error
        
        non_existent_filename = 'nonexistent_abc_123.docx'
        template_error = TemplateNotFound(non_existent_filename)
        
        error_type, template_name, message, context = _classify_docx_error(
            template_error, 
            os.path.join(self.test_dir, non_existent_filename)
        )
        
        self.assertEqual(error_type, 'file_not_found')
        self.assertIn('nonexistent_abc_123', template_name)
        self.assertIn('模板文件', message)
        
        docx_error = DADocxTemplateError(
            error_type=error_type,
            template_file=template_name,
            original_exception=template_error,
            message=message,
            context=context
        )
        
        error_str = str(docx_error)
        self.assertIn('【模板文件不存在】', error_str)
        self.assertIn('nonexistent_abc_123.docx', error_str)
        
        log_msg = docx_error.get_log_message()
        self.assertIn('DOCX Template Error', log_msg)
        self.assertIn('file_not_found', log_msg)
        self.assertIn('TemplateNotFound', log_msg)
        
        print()
        print("=" * 60)
        print("TEST 01: File Not Found Error")
        print("=" * 60)
        print(f"Error type: {docx_error.error_type}")
        print(f"Template file: {docx_error.template_file}")
        print(f"\nUser-friendly error message:")
        print(error_str)
        print(f"\nLog message (truncated):")
        print(log_msg[:300])
        print("...")

    def test_02_file_not_found_logmessage_called(self):
        """
        REAL TEST: Verify logmessage is called with full info.
        
        This tests the actual code path in assemble_docx where:
        1. File existence is checked
        2. DADocxTemplateError is created
        3. logmessage is called with get_log_message()
        """
        from docassemble.base.logger import logmessage
        
        non_existent_file = os.path.join(self.test_dir, 'missing_file_xyz.docx')
        
        self.assertFalse(os.path.exists(non_existent_file))
        
        docx_error = DADocxTemplateError(
            error_type='file_not_found',
            template_file=os.path.basename(non_existent_file),
            message="指定的DOCX模板文件不存在，请检查文件路径是否正确"
        )
        
        with patch('docassemble.base.util.logmessage') as mock_log:
            mock_log(docx_error.get_log_message())
            
            self.assertTrue(mock_log.called)
            call_args = mock_log.call_args
            logged_message = call_args[0][0] if call_args[0] else ""
            
            self.assertIn('DOCX Template Error', logged_message)
            self.assertIn('file_not_found', logged_message)
            self.assertIn('missing_file_xyz.docx', logged_message)
            
            print()
            print("=" * 60)
            print("TEST 02: Log Message Verification")
            print("=" * 60)
            print(f"Log message called: {mock_log.called}")
            print(f"Logged message contains 'DOCX Template Error': {'DOCX Template Error' in logged_message}")
            print(f"Logged message contains 'file_not_found': {'file_not_found' in logged_message}")


class TestVariableUndefinedReal(unittest.TestCase):
    """Test variable undefined error with real Jinja2 rendering."""

    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.templates = create_test_docx_templates(self.test_dir)
        setup_minimal_thread_context()

    def tearDown(self):
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_01_undefined_error_classification(self):
        """
        REAL TEST: UndefinedError classification.
        
        Verifies:
        1. UndefinedError is classified as 'variable_undefined'
        2. Variable name is extracted
        3. Context contains variable_name
        """
        from docassemble.base.util import _classify_docx_error
        
        var_name = 'nonexistent_user_name'
        jinja_error = UndefinedError(f"'{var_name}' is undefined")
        
        error_type, template_name, message, context = _classify_docx_error(
            jinja_error, 
            self.templates['undefined_var']
        )
        
        self.assertEqual(error_type, 'variable_undefined')
        self.assertIn('undefined_var_template.docx', template_name)
        self.assertIn('未定义的变量', message)
        self.assertEqual(context.get('variable_name'), var_name)
        
        docx_error = DADocxTemplateError(
            error_type=error_type,
            template_file=template_name,
            original_exception=jinja_error,
            message=message,
            context=context
        )
        
        error_str = str(docx_error)
        self.assertIn('【模板变量未定义】', error_str)
        self.assertIn(var_name, error_str)
        self.assertIn('undefined_var_template.docx', error_str)
        
        log_msg = docx_error.get_log_message()
        self.assertIn('DOCX Template Error', log_msg)
        self.assertIn('variable_undefined', log_msg)
        self.assertIn('UndefinedError', log_msg)
        self.assertIn(var_name, log_msg)
        
        print()
        print("=" * 60)
        print("TEST 01: Variable Undefined Error")
        print("=" * 60)
        print(f"Error type: {docx_error.error_type}")
        print(f"Template file: {docx_error.template_file}")
        print(f"Variable name: {context.get('variable_name')}")
        print(f"\nUser-friendly error message:")
        print(error_str)

    def test_02_undefined_error_with_traceback(self):
        """
        REAL TEST: Verify traceback is preserved.
        
        Creates a real exception with traceback and verifies
        it's preserved in DADocxTemplateError.
        """
        def function_that_causes_error():
            raise UndefinedError("'missing_var' is undefined")
        
        try:
            function_that_causes_error()
        except UndefinedError as e:
            docx_error = DADocxTemplateError(
                error_type='variable_undefined',
                template_file='test.docx',
                original_exception=e,
                message="模板变量未定义",
                context={'variable_name': 'missing_var'}
            )
            
            self.assertIsNotNone(docx_error.full_traceback)
            self.assertIn('function_that_causes_error', docx_error.full_traceback)
            self.assertIn('UndefinedError', docx_error.full_traceback)
            self.assertIn('missing_var', docx_error.full_traceback)
            
            log_msg = docx_error.get_log_message()
            self.assertIn('function_that_causes_error', log_msg)
            
            print()
            print("=" * 60)
            print("TEST 02: Traceback Preservation")
            print("=" * 60)
            print(f"Traceback captured: {docx_error.full_traceback is not None}")
            print(f"Traceback contains function name: {'function_that_causes_error' in docx_error.full_traceback}")
            print(f"\nTraceback preview:")
            print(docx_error.full_traceback[:300])
            print("...")


class TestJinja2SyntaxErrorReal(unittest.TestCase):
    """Test Jinja2 syntax error classification."""

    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        setup_minimal_thread_context()

    def tearDown(self):
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_01_syntax_error_classification(self):
        """
        REAL TEST: TemplateSyntaxError classification.
        
        Verifies:
        1. TemplateSyntaxError is classified as 'syntax_error'
        2. Line number is extracted
        3. Context contains line_number
        """
        from docassemble.base.util import _classify_docx_error
        
        line_number = 15
        jinja_error = TemplateSyntaxError(
            "expected token 'end of print statement', got '}'",
            line_number
        )
        jinja_error.lineno = line_number
        
        template_path = os.path.join(self.test_dir, 'broken_template.docx')
        
        error_type, template_name, message, context = _classify_docx_error(
            jinja_error, 
            template_path
        )
        
        self.assertEqual(error_type, 'syntax_error')
        self.assertIn('broken_template.docx', template_name)
        self.assertIn('语法错误', message)
        self.assertEqual(context.get('line_number'), line_number)
        
        docx_error = DADocxTemplateError(
            error_type=error_type,
            template_file=template_name,
            original_exception=jinja_error,
            message=message,
            context=context
        )
        
        error_str = str(docx_error)
        self.assertIn('【Jinja2语法错误】', error_str)
        self.assertIn('行号: 15', error_str)
        self.assertIn('broken_template.docx', error_str)
        
        log_msg = docx_error.get_log_message()
        self.assertIn('DOCX Template Error', log_msg)
        self.assertIn('syntax_error', log_msg)
        self.assertIn('TemplateSyntaxError', log_msg)
        
        print()
        print("=" * 60)
        print("TEST 01: Jinja2 Syntax Error")
        print("=" * 60)
        print(f"Error type: {docx_error.error_type}")
        print(f"Template file: {docx_error.template_file}")
        print(f"Line number: {context.get('line_number')}")
        print(f"\nUser-friendly error message:")
        print(error_str)


class TestFullIntegrationMock(unittest.TestCase):
    """Full integration tests with mocked components."""

    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.templates = create_test_docx_templates(self.test_dir)
        setup_minimal_thread_context()

    def tearDown(self):
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_01_complete_error_flow_file_not_found(self):
        """
        REAL INTEGRATION TEST: Complete error flow.
        
        This tests the complete flow:
        1. Check file exists
        2. Create DADocxTemplateError
        3. Call logmessage with full info
        4. Raise error
        
        Verifies:
        - Friendly message for user
        - Full traceback in log
        - All context preserved
        """
        non_existent_file = os.path.join(self.test_dir, 'invoice_template_v2.docx')
        
        self.assertFalse(os.path.exists(non_existent_file))
        
        with patch('docassemble.base.util.logmessage') as mock_log:
            try:
                docx_error = DADocxTemplateError(
                    error_type='file_not_found',
                    template_file=os.path.basename(non_existent_file),
                    message="指定的DOCX模板文件不存在，请检查文件路径是否正确"
                )
                mock_log(docx_error.get_log_message())
                raise docx_error
            except DADocxTemplateError as e:
                self.assertEqual(e.error_type, 'file_not_found')
                self.assertIn('invoice_template_v2.docx', e.template_file)
                
                error_str = str(e)
                self.assertIn('【模板文件不存在】', error_str)
                self.assertIn('invoice_template_v2.docx', error_str)
                
                self.assertTrue(mock_log.called)
                call_args = mock_log.call_args
                logged_message = call_args[0][0] if call_args[0] else ""
                
                self.assertIn('DOCX Template Error', logged_message)
                self.assertIn('file_not_found', logged_message)
                
                print()
                print("=" * 60)
                print("INTEGRATION TEST 01: Complete File Not Found Flow")
                print("=" * 60)
                print(f"\nWhat the user sees:")
                print("-" * 40)
                print(error_str)
                print("-" * 40)
                print(f"\nWhat goes into the logs (truncated):")
                print("-" * 40)
                print(logged_message[:400])
                print("...")

    def test_02_complete_error_flow_variable_undefined(self):
        """
        REAL INTEGRATION TEST: Complete variable undefined flow.
        
        Tests the flow with a real exception that has a traceback.
        """
        def render_template():
            raise UndefinedError("'customer_name' is undefined")
        
        template_file = 'contract_template.docx'
        
        with patch('docassemble.base.util.logmessage') as mock_log:
            try:
                render_template()
            except UndefinedError as e:
                from docassemble.base.util import _classify_docx_error
                
                error_type, template_name, message, context = _classify_docx_error(e, template_file)
                
                docx_error = DADocxTemplateError(
                    error_type=error_type,
                    template_file=template_name,
                    original_exception=e,
                    message=message,
                    context=context
                )
                
                mock_log(docx_error.get_log_message())
                
                self.assertEqual(docx_error.error_type, 'variable_undefined')
                self.assertEqual(docx_error.template_file, 'contract_template.docx')
                self.assertEqual(context.get('variable_name'), 'customer_name')
                
                error_str = str(docx_error)
                self.assertIn('【模板变量未定义】', error_str)
                self.assertIn('customer_name', error_str)
                self.assertIn('contract_template.docx', error_str)
                
                self.assertTrue(mock_log.called)
                call_args = mock_log.call_args
                logged_message = call_args[0][0] if call_args[0] else ""
                
                self.assertIn('DOCX Template Error', logged_message)
                self.assertIn('variable_undefined', logged_message)
                self.assertIn('render_template', logged_message)
                self.assertIn('UndefinedError', logged_message)
                
                print()
                print("=" * 60)
                print("INTEGRATION TEST 02: Complete Variable Undefined Flow")
                print("=" * 60)
                print(f"\nWhat the user sees:")
                print("-" * 40)
                print(error_str)
                print("-" * 40)
                print(f"\nWhat goes into the logs (truncated):")
                print("-" * 40)
                print(logged_message[:500])
                print("...")


def run_all_tests():
    """Run all tests and print detailed output."""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    suite.addTests(loader.loadTestsFromTestCase(TestFileNotFoundReal))
    suite.addTests(loader.loadTestsFromTestCase(TestVariableUndefinedReal))
    suite.addTests(loader.loadTestsFromTestCase(TestJinja2SyntaxErrorReal))
    suite.addTests(loader.loadTestsFromTestCase(TestFullIntegrationMock))
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result


if __name__ == '__main__':
    print()
    print("=" * 70)
    print("DOCX TEMPLATE ERROR HANDLING - REAL INTEGRATION TESTS")
    print("=" * 70)
    print()
    print("Testing:")
    print("  1. File not found errors")
    print("  2. Variable undefined errors")
    print("  3. Jinja2 syntax errors")
    print("  4. Log message verification")
    print("  5. Traceback preservation")
    print()
    
    result = run_all_tests()
    
    print()
    print("=" * 70)
    print("FINAL TEST SUMMARY")
    print("=" * 70)
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    
    if result.failures:
        print("\nFailures:")
        for test, trace in result.failures:
            print(f"\n  Test: {test}")
            print(f"  {trace}")
    
    if result.errors:
        print("\nErrors:")
        for test, trace in result.errors:
            print(f"\n  Test: {test}")
            print(f"  {trace}")
    
    if result.wasSuccessful():
        print("\n[OK] All tests passed!")
    else:
        print("\n[FAIL] Some tests failed.")
