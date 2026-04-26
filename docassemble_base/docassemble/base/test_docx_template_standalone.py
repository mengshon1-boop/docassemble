"""
Standalone integration tests for DOCX template error handling.

This test file does NOT require full docassemble initialization.
It tests the core error handling logic directly.

Test coverage:
1. File not found → DADocxTemplateError (file_not_found)
2. Variable undefined → DADocxTemplateError (variable_undefined)  
3. Jinja2 syntax error → DADocxTemplateError (syntax_error)
4. Log message contains full traceback
5. User-friendly error messages
"""
import unittest
import os
import sys
import tempfile
import shutil
import traceback
from unittest.mock import MagicMock, patch
from types import SimpleNamespace

project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from jinja2.exceptions import (
    TemplateError, 
    TemplateNotFound, 
    TemplateSyntaxError, 
    UndefinedError
)
from docxtpl import DocxTemplate
from docx import Document

from docassemble.base.error import DADocxTemplateError, DAError
from docassemble.base.test_docx_template_helper import create_test_docx_templates


def _classify_docx_error_simple(exception, template_file):
    """
    Simplified version of _classify_docx_error from util.py.
    Used for testing without full docassemble initialization.
    """
    import re
    
    error_type = 'render_error'
    message = "模板渲染过程中发生错误，请检查模板内容和变量数据"
    context = {}
    
    if isinstance(exception, TemplateNotFound):
        error_type = 'file_not_found'
        message = "模板文件不存在，请检查文件路径是否正确"
        
    elif isinstance(exception, TemplateSyntaxError):
        error_type = 'syntax_error'
        message = "Jinja2语法错误，请检查模板中的{{ }}、{% %}等语法是否正确"
        if hasattr(exception, 'lineno') and exception.lineno:
            context['line_number'] = exception.lineno
            
    elif isinstance(exception, UndefinedError):
        error_type = 'variable_undefined'
        message = "模板中引用了未定义的变量，请检查变量名拼写"
        
        error_str = str(exception)
        import re
        var_match = re.search(r"'([^']+)' is undefined", error_str)
        if var_match:
            context['variable_name'] = var_match.group(1)
        else:
            var_match2 = re.search(r"'([^']+)'", error_str)
            if var_match2:
                context['variable_name'] = var_match2.group(1)
    
    elif isinstance(exception, TemplateError):
        error_type = 'render_error'
        message = f"模板渲染错误: {str(exception)}"
    
    template_basename = os.path.basename(template_file) if template_file else 'unknown'
    
    return error_type, template_basename, message, context


class TestDADocxTemplateErrorCore(unittest.TestCase):
    """Test the core DADocxTemplateError class."""

    def test_01_file_not_found_error(self):
        """Test file not found error type."""
        error = DADocxTemplateError(
            error_type='file_not_found',
            template_file='invoice.docx',
            message="模板文件不存在"
        )
        
        self.assertEqual(error.error_type, 'file_not_found')
        self.assertEqual(error.template_file, 'invoice.docx')
        
        error_str = str(error)
        self.assertIn('【模板文件不存在】', error_str)
        self.assertIn('invoice.docx', error_str)
        
        print()
        print("=" * 60)
        print("TEST 01: File Not Found Error")
        print("=" * 60)
        print(f"Error type: {error.error_type}")
        print(f"Template file: {error.template_file}")
        print(f"\nUser-friendly message:")
        print(error_str)

    def test_02_variable_undefined_error(self):
        """Test variable undefined error type."""
        original_error = UndefinedError("'customer_name' is undefined")
        
        error = DADocxTemplateError(
            error_type='variable_undefined',
            template_file='contract.docx',
            original_exception=original_error,
            context={'variable_name': 'customer_name'}
        )
        
        self.assertEqual(error.error_type, 'variable_undefined')
        self.assertEqual(error.original_exception, original_error)
        
        error_str = str(error)
        self.assertIn('【模板变量未定义】', error_str)
        self.assertIn('customer_name', error_str)
        self.assertIn('contract.docx', error_str)
        
        print()
        print("=" * 60)
        print("TEST 02: Variable Undefined Error")
        print("=" * 60)
        print(f"Error type: {error.error_type}")
        print(f"Template file: {error.template_file}")
        print(f"Variable name: customer_name")
        print(f"\nUser-friendly message:")
        print(error_str)

    def test_03_syntax_error(self):
        """Test Jinja2 syntax error type."""
        original_error = TemplateSyntaxError(
            "expected token 'end of print statement', got '}'",
            15
        )
        original_error.lineno = 15
        
        error = DADocxTemplateError(
            error_type='syntax_error',
            template_file='letter.docx',
            original_exception=original_error,
            context={'line_number': 15}
        )
        
        self.assertEqual(error.error_type, 'syntax_error')
        
        error_str = str(error)
        self.assertIn('【Jinja2语法错误】', error_str)
        self.assertIn('行号: 15', error_str)
        self.assertIn('letter.docx', error_str)
        
        print()
        print("=" * 60)
        print("TEST 03: Jinja2 Syntax Error")
        print("=" * 60)
        print(f"Error type: {error.error_type}")
        print(f"Template file: {error.template_file}")
        print(f"Line number: 15")
        print(f"\nUser-friendly message:")
        print(error_str)

    def test_04_traceback_preservation(self):
        """Test that original traceback is preserved."""
        
        def nested_function_that_fails():
            raise UndefinedError("'missing_var' is undefined")
        
        try:
            nested_function_that_fails()
        except UndefinedError as e:
            error = DADocxTemplateError(
                error_type='variable_undefined',
                template_file='test.docx',
                original_exception=e,
                context={'variable_name': 'missing_var'}
            )
            
            self.assertIsNotNone(error.full_traceback)
            self.assertIn('nested_function_that_fails', error.full_traceback)
            self.assertIn('UndefinedError', error.full_traceback)
            self.assertIn('missing_var', error.full_traceback)
            
            print()
            print("=" * 60)
            print("TEST 04: Traceback Preservation")
            print("=" * 60)
            print(f"Traceback captured: {error.full_traceback is not None}")
            print(f"Contains function name: {'nested_function_that_fails' in error.full_traceback}")
            print(f"\nTraceback preview:")
            print(error.full_traceback[:400])
            print("...")

    def test_05_log_message_contains_all_info(self):
        """Test get_log_message() contains all necessary info."""
        
        def function_with_error():
            raise ValueError("Original error with traceback")
        
        try:
            function_with_error()
        except ValueError as e:
            error = DADocxTemplateError(
                error_type='render_error',
                template_file='report.docx',
                original_exception=e,
                message="渲染过程中发生错误"
            )
            
            log_msg = error.get_log_message()
            
            self.assertIn('DOCX Template Error', log_msg)
            self.assertIn('render_error', log_msg)
            self.assertIn('report.docx', log_msg)
            self.assertIn('ValueError', log_msg)
            self.assertIn('function_with_error', log_msg)
            self.assertIn('Original error', log_msg)
            
            print()
            print("=" * 60)
            print("TEST 05: Log Message Content")
            print("=" * 60)
            print(f"Contains 'DOCX Template Error': {'DOCX Template Error' in log_msg}")
            print(f"Contains 'render_error': {'render_error' in log_msg}")
            print(f"Contains 'report.docx': {'report.docx' in log_msg}")
            print(f"Contains 'ValueError': {'ValueError' in log_msg}")
            print(f"\nLog message preview:")
            print(log_msg[:500])
            print("...")


class TestErrorClassificationReal(unittest.TestCase):
    """Test error classification with real Jinja2 exceptions."""

    def setUp(self):
        self.test_dir = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_01_classify_template_not_found(self):
        """Test classification of TemplateNotFound."""
        template_path = os.path.join(self.test_dir, 'missing.docx')
        jinja_error = TemplateNotFound('missing.docx')
        
        error_type, template_name, message, context = _classify_docx_error_simple(
            jinja_error, template_path
        )
        
        self.assertEqual(error_type, 'file_not_found')
        self.assertEqual(template_name, 'missing.docx')
        self.assertIn('模板文件不存在', message)
        
        print()
        print("=" * 60)
        print("CLASSIFICATION TEST 01: TemplateNotFound")
        print("=" * 60)
        print(f"Error type: {error_type}")
        print(f"Template name: {template_name}")
        print(f"Message: {message}")

    def test_02_classify_undefined_error(self):
        """Test classification of UndefinedError."""
        template_path = os.path.join(self.test_dir, 'template.docx')
        jinja_error = UndefinedError("'user_address' is undefined")
        
        error_type, template_name, message, context = _classify_docx_error_simple(
            jinja_error, template_path
        )
        
        self.assertEqual(error_type, 'variable_undefined')
        self.assertEqual(template_name, 'template.docx')
        self.assertIn('未定义的变量', message)
        self.assertEqual(context.get('variable_name'), 'user_address')
        
        print()
        print("=" * 60)
        print("CLASSIFICATION TEST 02: UndefinedError")
        print("=" * 60)
        print(f"Error type: {error_type}")
        print(f"Template name: {template_name}")
        print(f"Variable name: {context.get('variable_name')}")
        print(f"Message: {message}")

    def test_03_classify_syntax_error(self):
        """Test classification of TemplateSyntaxError."""
        template_path = os.path.join(self.test_dir, 'broken.docx')
        jinja_error = TemplateSyntaxError(
            "unexpected end of template",
            25
        )
        jinja_error.lineno = 25
        
        error_type, template_name, message, context = _classify_docx_error_simple(
            jinja_error, template_path
        )
        
        self.assertEqual(error_type, 'syntax_error')
        self.assertEqual(template_name, 'broken.docx')
        self.assertIn('语法错误', message)
        self.assertEqual(context.get('line_number'), 25)
        
        print()
        print("=" * 60)
        print("CLASSIFICATION TEST 03: TemplateSyntaxError")
        print("=" * 60)
        print(f"Error type: {error_type}")
        print(f"Template name: {template_name}")
        print(f"Line number: {context.get('line_number')}")
        print(f"Message: {message}")


class TestRealDocxTemplateOperations(unittest.TestCase):
    """Test with real DOCX template files."""

    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.templates = create_test_docx_templates(self.test_dir)

    def tearDown(self):
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_01_create_valid_docx_template(self):
        """Test creating a real DOCX template with Jinja2 variables."""
        template_path = self.templates['valid']
        
        self.assertTrue(os.path.exists(template_path))
        
        doc = Document(template_path)
        paragraphs = [p.text for p in doc.paragraphs]
        
        found_jinja2 = False
        for p in paragraphs:
            if '{{' in p and '}}' in p:
                found_jinja2 = True
                break
        
        self.assertTrue(found_jinja2, f"Expected Jinja2 variables in paragraphs: {paragraphs}")
        
        print()
        print("=" * 60)
        print("REAL DOCX TEST 01: Valid Template Creation")
        print("=" * 60)
        print(f"Template path: {template_path}")
        print(f"File exists: {os.path.exists(template_path)}")
        print(f"Paragraphs: {paragraphs}")
        print(f"Contains Jinja2 variables: {found_jinja2}")

    def test_02_docxtpl_can_load_template(self):
        """Test that docxtpl can load our template."""
        template_path = self.templates['valid']
        
        doc = DocxTemplate(template_path)
        self.assertIsNotNone(doc)
        
        print()
        print("=" * 60)
        print("REAL DOCX TEST 02: DocxTemplate Load")
        print("=" * 60)
        print(f"Template loaded successfully: {doc is not None}")

    def test_03_complete_error_flow_file_not_found(self):
        """Test complete error flow for file not found."""
        non_existent_file = os.path.join(self.test_dir, 'nonexistent_abc.docx')
        
        self.assertFalse(os.path.exists(non_existent_file))
        
        log_messages = []
        def mock_log(message):
            log_messages.append(message)
        
        jinja_error = TemplateNotFound(non_existent_file)
        
        error_type, template_name, message, context = _classify_docx_error_simple(
            jinja_error, non_existent_file
        )
        
        docx_error = DADocxTemplateError(
            error_type=error_type,
            template_file=template_name,
            original_exception=jinja_error,
            message=message,
            context=context
        )
        
        mock_log(docx_error.get_log_message())
        
        self.assertEqual(docx_error.error_type, 'file_not_found')
        self.assertIn('nonexistent_abc', docx_error.template_file)
        
        error_str = str(docx_error)
        self.assertIn('【模板文件不存在】', error_str)
        
        self.assertEqual(len(log_messages), 1)
        log_msg = log_messages[0]
        self.assertIn('DOCX Template Error', log_msg)
        self.assertIn('file_not_found', log_msg)
        self.assertIn('TemplateNotFound', log_msg)
        
        print()
        print("=" * 60)
        print("COMPLETE FLOW TEST 01: File Not Found")
        print("=" * 60)
        print(f"\nWhat the user sees:")
        print("-" * 40)
        print(error_str)
        print("-" * 40)
        print(f"\nWhat goes into the logs:")
        print("-" * 40)
        print(log_msg[:400])
        print("...")

    def test_04_complete_error_flow_variable_undefined(self):
        """Test complete error flow for variable undefined."""
        
        def render_attempt():
            raise UndefinedError("'client_name' is undefined")
        
        template_file = 'agreement.docx'
        
        log_messages = []
        def mock_log(message):
            log_messages.append(message)
        
        try:
            render_attempt()
        except UndefinedError as e:
            error_type, template_name, message, context = _classify_docx_error_simple(
                e, template_file
            )
            
            docx_error = DADocxTemplateError(
                error_type=error_type,
                template_file=template_name,
                original_exception=e,
                message=message,
                context=context
            )
            
            mock_log(docx_error.get_log_message())
            
            self.assertEqual(docx_error.error_type, 'variable_undefined')
            self.assertEqual(docx_error.template_file, 'agreement.docx')
            self.assertEqual(context.get('variable_name'), 'client_name')
            
            error_str = str(docx_error)
            self.assertIn('【模板变量未定义】', error_str)
            self.assertIn('client_name', error_str)
            self.assertIn('agreement.docx', error_str)
            
            self.assertEqual(len(log_messages), 1)
            log_msg = log_messages[0]
            self.assertIn('DOCX Template Error', log_msg)
            self.assertIn('variable_undefined', log_msg)
            self.assertIn('render_attempt', log_msg)
            self.assertIn('UndefinedError', log_msg)
            self.assertIn('client_name', log_msg)
            
            print()
            print("=" * 60)
            print("COMPLETE FLOW TEST 02: Variable Undefined")
            print("=" * 60)
            print(f"\nWhat the user sees:")
            print("-" * 40)
            print(error_str)
            print("-" * 40)
            print(f"\nWhat goes into the logs:")
            print("-" * 40)
            print(log_msg[:500])
            print("...")

    def test_05_complete_error_flow_syntax_error(self):
        """Test complete error flow for syntax error."""
        
        jinja_error = TemplateSyntaxError(
            "expected 'endif', got 'end of template'",
            42
        )
        jinja_error.lineno = 42
        
        template_file = 'report_template.docx'
        
        log_messages = []
        def mock_log(message):
            log_messages.append(message)
        
        error_type, template_name, message, context = _classify_docx_error_simple(
            jinja_error, template_file
        )
        
        docx_error = DADocxTemplateError(
            error_type=error_type,
            template_file=template_name,
            original_exception=jinja_error,
            message=message,
            context=context
        )
        
        mock_log(docx_error.get_log_message())
        
        self.assertEqual(docx_error.error_type, 'syntax_error')
        self.assertEqual(docx_error.template_file, 'report_template.docx')
        self.assertEqual(context.get('line_number'), 42)
        
        error_str = str(docx_error)
        self.assertIn('【Jinja2语法错误】', error_str)
        self.assertIn('行号: 42', error_str)
        
        self.assertEqual(len(log_messages), 1)
        log_msg = log_messages[0]
        self.assertIn('DOCX Template Error', log_msg)
        self.assertIn('syntax_error', log_msg)
        self.assertIn('TemplateSyntaxError', log_msg)
        
        print()
        print("=" * 60)
        print("COMPLETE FLOW TEST 03: Syntax Error")
        print("=" * 60)
        print(f"\nWhat the user sees:")
        print("-" * 40)
        print(error_str)
        print("-" * 40)
        print(f"\nWhat goes into the logs:")
        print("-" * 40)
        print(log_msg[:400])
        print("...")


def run_all_tests():
    """Run all tests and print detailed output."""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    suite.addTests(loader.loadTestsFromTestCase(TestDADocxTemplateErrorCore))
    suite.addTests(loader.loadTestsFromTestCase(TestErrorClassificationReal))
    suite.addTests(loader.loadTestsFromTestCase(TestRealDocxTemplateOperations))
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result


if __name__ == '__main__':
    print()
    print("=" * 70)
    print("DOCX TEMPLATE ERROR HANDLING - STANDALONE INTEGRATION TESTS")
    print("=" * 70)
    print()
    print("Testing:")
    print("  1. DADocxTemplateError core functionality")
    print("  2. Error classification (file_not_found, variable_undefined, syntax_error)")
    print("  3. Real DOCX template operations")
    print("  4. Traceback preservation")
    print("  5. Log message formatting")
    print("  6. Complete error flow simulation")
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
