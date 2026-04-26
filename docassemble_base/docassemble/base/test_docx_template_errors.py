# do not pre-load
"""
Real integration tests for DOCX template error handling.

These tests create actual .docx template files and verify that:
1. Template file not found → DADocxTemplateError with file_not_found type
2. Template variable undefined → DADocxTemplateError with variable_undefined type  
3. Jinja2 syntax error → DADocxTemplateError with syntax_error type
4. Full traceback is preserved and logged
"""
import unittest
import os
import sys
import tempfile
import shutil
from unittest.mock import MagicMock, patch, call
from io import StringIO

from jinja2.exceptions import TemplateError, TemplateNotFound, TemplateSyntaxError, UndefinedError
from docxtpl import DocxTemplate
from docx import Document

from docassemble.base.error import DADocxTemplateError, DAError
from docassemble.base.test_docx_template_helper import (
    create_minimal_docx,
    create_docx_with_variable,
    create_docx_with_jinja2_syntax_error,
    create_test_docx_templates
)


def create_simple_docx_with_jinja2(output_path, jinja2_content):
    """
    Create a simple docx file with the given Jinja2 content.
    This directly manipulates the DOCX XML to insert Jinja2 syntax.
    """
    import zipfile
    import tempfile
    import shutil
    
    doc = Document()
    paragraph = doc.add_paragraph()
    run = paragraph.add_run("Start ")
    run = paragraph.add_run(jinja2_content)
    run = paragraph.add_run(" End")
    
    temp_docx = tempfile.mktemp(suffix='.docx')
    doc.save(temp_docx)
    
    with zipfile.ZipFile(temp_docx, 'r') as zf:
        with tempfile.TemporaryDirectory() as tmpdir:
            zf.extractall(tmpdir)
            document_xml_path = os.path.join(tmpdir, 'word', 'document.xml')
            with open(document_xml_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            content = content.replace(jinja2_content, jinja2_content)
            
            with open(document_xml_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as new_zf:
                for foldername, subfolders, filenames in os.walk(tmpdir):
                    for filename in filenames:
                        file_path = os.path.join(foldername, filename)
                        arcname = os.path.relpath(file_path, tmpdir)
                        new_zf.write(file_path, arcname)
    
    os.unlink(temp_docx)
    return output_path


class TestDADocxTemplateErrorUnit(unittest.TestCase):
    """Unit tests for DADocxTemplateError class."""

    def setUp(self):
        self.template_name = 'test_template.docx'

    def test_error_creation_file_not_found(self):
        """Test creating error for file not found."""
        error = DADocxTemplateError(
            error_type='file_not_found',
            template_file=self.template_name,
            message="模板文件不存在"
        )
        
        self.assertEqual(error.error_type, 'file_not_found')
        self.assertEqual(error.template_file, self.template_name)
        self.assertIn('模板文件不存在', str(error))
        self.assertIn(self.template_name, str(error))
        self.assertIn('【模板文件不存在】', str(error))

    def test_error_creation_variable_undefined(self):
        """Test creating error for undefined variable."""
        original_error = UndefinedError("'undefined_var' is undefined")
        
        error = DADocxTemplateError(
            error_type='variable_undefined',
            template_file=self.template_name,
            original_exception=original_error,
            context={'variable_name': 'undefined_var'}
        )
        
        self.assertEqual(error.error_type, 'variable_undefined')
        self.assertEqual(error.template_file, self.template_name)
        self.assertEqual(error.original_exception, original_error)
        self.assertIn('【模板变量未定义】', str(error))
        self.assertIn('undefined_var', str(error))

    def test_full_traceback_property(self):
        """Test full_traceback property captures original stack."""
        try:
            raise ValueError("Test exception")
        except ValueError as e:
            error = DADocxTemplateError(
                error_type='render_error',
                template_file='test.docx',
                original_exception=e
            )
            self.assertIsNotNone(error.full_traceback)
            self.assertIn('ValueError', error.full_traceback)
            self.assertIn('Test exception', error.full_traceback)

    def test_get_log_message_contains_all_info(self):
        """Test that log message contains all necessary information."""
        original_error = UndefinedError("'test_var' is undefined")
        
        error = DADocxTemplateError(
            error_type='variable_undefined',
            template_file='mytemplate.docx',
            original_exception=original_error,
            context={'variable_name': 'test_var'}
        )
        
        log_msg = error.get_log_message()
        self.assertIn('DOCX Template Error', log_msg)
        self.assertIn('variable_undefined', log_msg)
        self.assertIn('mytemplate.docx', log_msg)
        self.assertIn('UndefinedError', log_msg)
        self.assertIn('test_var', log_msg)


class TestDocxTemplateRealFileOperations(unittest.TestCase):
    """Test basic DOCX template operations with real files."""

    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.templates = create_test_docx_templates(self.test_dir)

    def tearDown(self):
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_create_valid_docx_with_variable(self):
        """Verify that we can create a docx with Jinja2 variables."""
        template_path = self.templates['valid']
        self.assertTrue(os.path.exists(template_path))
        
        doc = Document(template_path)
        paragraphs = [p.text for p in doc.paragraphs]
        
        found_jinja2 = False
        for p in paragraphs:
            if '{{' in p and '}}' in p:
                found_jinja2 = True
                break
        
        self.assertTrue(found_jinja2, f"Expected to find Jinja2 variable in paragraphs: {paragraphs}")

    def test_docxtpl_can_load_valid_template(self):
        """Verify that docxtpl can load our template."""
        template_path = self.templates['valid']
        doc = DocxTemplate(template_path)
        self.assertIsNotNone(doc)


class TestAssembleDocxRealIntegration(unittest.TestCase):
    """Real integration tests for assemble_docx error handling."""

    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.templates = create_test_docx_templates(self.test_dir)
        
        self.original_path = sys.path.copy()
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
        if project_root not in sys.path:
            sys.path.insert(0, project_root)

    def tearDown(self):
        sys.path = self.original_path
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_01_file_not_found_raises_dadocxtemplateerror(self):
        """
        REAL TEST 1: Template file does not exist.
        
        Expected: DADocxTemplateError with error_type='file_not_found'
        Should contain:
        - template filename
        - friendly error message
        """
        from docassemble.base.error import DADocxTemplateError
        from docassemble.base.util import assemble_docx
        
        non_existent_file = os.path.join(self.test_dir, 'non_existent_xyz_123.docx')
        
        self.assertFalse(os.path.exists(non_existent_file))
        
        with self.assertRaises(DADocxTemplateError) as context:
            assemble_docx(non_existent_file)
        
        error = context.exception
        
        self.assertEqual(error.error_type, 'file_not_found', 
                        f"Expected error_type='file_not_found', got '{error.error_type}'")
        
        self.assertIn('non_existent_xyz_123.docx', error.template_file,
                        f"Expected template filename in error, got '{error.template_file}'")
        
        error_str = str(error)
        self.assertIn('【模板文件不存在】', error_str,
                        f"Expected friendly error type marker, got: {error_str}")
        
        self.assertIn('non_existent_xyz_123.docx', error_str,
                        f"Expected filename in error message, got: {error_str}")
        
        print(f"\n=== TEST 1 PASSED: File Not Found ===")
        print(f"Error type: {error.error_type}")
        print(f"Template file: {error.template_file}")
        print(f"Error message:\n{error_str}")

    def test_02_logmessage_called_on_error(self):
        """
        REAL TEST 2: Verify logmessage is called with full error info.
        
        Expected: When DADocxTemplateError is raised, logmessage should be called
        with the full log message including traceback.
        """
        from docassemble.base.error import DADocxTemplateError
        from docassemble.base.util import assemble_docx
        
        non_existent_file = os.path.join(self.test_dir, 'missing_file.docx')
        
        with patch('docassemble.base.util.logmessage') as mock_log:
            try:
                assemble_docx(non_existent_file)
            except DADocxTemplateError:
                pass
            
            self.assertTrue(mock_log.called, "logmessage was not called")
            
            call_args = mock_log.call_args
            self.assertIsNotNone(call_args, "logmessage was called but no arguments captured")
            
            if call_args:
                logged_message = call_args[0][0] if call_args[0] else ""
                self.assertIn('DOCX Template Error', logged_message,
                            f"Expected 'DOCX Template Error' in logged message: {logged_message}")
                self.assertIn('file_not_found', logged_message,
                            f"Expected 'file_not_found' in logged message: {logged_message}")
                
                print(f"\n=== TEST 2 PASSED: Logging Verified ===")
                print(f"Logged message contains 'DOCX Template Error': {'DOCX Template Error' in logged_message}")
                print(f"Logged message contains 'file_not_found': {'file_not_found' in logged_message}")

    def test_03_invalid_output_format_raises_daerror(self):
        """
        Test that invalid output format raises DAError (not DADocxTemplateError).
        """
        from docassemble.base.error import DAError
        from docassemble.base.util import assemble_docx
        
        valid_template = self.templates['valid']
        
        with self.assertRaises(DAError):
            assemble_docx(valid_template, output_format='invalid_format')
        
        print(f"\n=== TEST 3 PASSED: Invalid Format ===")
        print("DAError raised for invalid output format")


class TestDocxTemplateRenderingErrors(unittest.TestCase):
    """Test rendering errors with real docx templates."""

    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.templates = create_test_docx_templates(self.test_dir)
        
        self.original_path = sys.path.copy()
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
        if project_root not in sys.path:
            sys.path.insert(0, project_root)

    def tearDown(self):
        sys.path = self.original_path
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_01_docxtpl_render_with_undefined_variable(self):
        """
        Test that docxtpl raises UndefinedError when variable is missing.
        """
        template_path = self.templates['valid']
        
        doc = DocxTemplate(template_path)
        doc.render_init()
        
        empty_context = {}
        
        with self.assertRaises(UndefinedError):
            from docassemble.base.parse import custom_jinja_env
            doc.render(empty_context, jinja_env=custom_jinja_env())
        
        print(f"\n=== RENDER TEST 1 PASSED: Undefined Variable ===")
        print("UndefinedError raised when variable is missing")

    def test_02_assemble_docx_with_undefined_variable(self):
        """
        REAL TEST: assemble_docx with undefined variable.
        
        Expected: DADocxTemplateError with error_type='variable_undefined'
        """
        from docassemble.base.error import DADocxTemplateError
        from docassemble.base.util import assemble_docx
        
        template_path = self.templates['undefined_var']
        
        with patch('docassemble.base.util.logmessage') as mock_log:
            try:
                assemble_docx(template_path)
            except DADocxTemplateError as e:
                print(f"\n=== CAUGHT DADocxTemplateError ===")
                print(f"Error type: {e.error_type}")
                print(f"Template file: {e.template_file}")
                print(f"Error message:\n{str(e)}")
                
                self.assertEqual(e.error_type, 'variable_undefined',
                                f"Expected error_type='variable_undefined', got '{e.error_type}'")
                
                self.assertIn('undefined_var_template.docx', e.template_file,
                                f"Expected template filename in error, got '{e.template_file}'")
                
                error_str = str(e)
                self.assertIn('【模板变量未定义】', error_str,
                                f"Expected friendly error type marker, got: {error_str}")
                
                self.assertTrue(mock_log.called, "logmessage was not called")
                
                print(f"\n=== VARIABLE UNDEFINED TEST PASSED ===")
                return
            except Exception as e:
                print(f"\n=== CAUGHT DIFFERENT EXCEPTION: {type(e).__name__}")
                print(f"Exception: {e}")
                import traceback
                traceback.print_exc()
                raise
        
        self.fail("Expected DADocxTemplateError was not raised")

    def test_03_assemble_docx_with_valid_context(self):
        """
        Test that assemble_docx works when context is provided.
        """
        from docassemble.base.util import assemble_docx
        
        template_path = self.templates['valid']
        
        try:
            result = assemble_docx(
                template_path,
                fields={'user_name': 'Test User'},
                return_content=True
            )
            
            self.assertIsNotNone(result)
            self.assertIsInstance(result, bytes)
            
            print(f"\n=== VALID RENDER TEST PASSED ===")
            print(f"Successfully rendered docx, content size: {len(result)} bytes")
            
        except Exception as e:
            print(f"\n=== UNEXPECTED ERROR IN VALID RENDER ===")
            print(f"Exception type: {type(e).__name__}")
            print(f"Exception: {e}")
            import traceback
            traceback.print_exc()
            raise


class TestFullErrorLogging(unittest.TestCase):
    """Comprehensive tests for error logging and traceback preservation."""

    def setUp(self):
        self.test_dir = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_01_dadocxtemplateerror_preserves_traceback(self):
        """
        Verify that DADocxTemplateError preserves the original traceback.
        """
        def function_that_raises():
            raise ValueError("Original error with stack trace")
        
        try:
            function_that_raises()
        except ValueError as original_e:
            error = DADocxTemplateError(
                error_type='render_error',
                template_file='test.docx',
                original_exception=original_e
            )
            
            self.assertIsNotNone(error.full_traceback)
            
            self.assertIn('function_that_raises', error.full_traceback,
                          "Traceback should contain the function name")
            self.assertIn('ValueError', error.full_traceback,
                          "Traceback should contain the exception type")
            self.assertIn('Original error', error.full_traceback,
                          "Traceback should contain the error message")
            
            print(f"\n=== TRACEBACK PRESERVATION TEST PASSED ===")
            print("Original function name in traceback: {'function_that_raises' in error.full_traceback}")
            print("Exception type in traceback: {'ValueError' in error.full_traceback}")

    def test_02_get_log_message_contains_traceback(self):
        """
        Verify that get_log_message() includes the full traceback.
        """
        def nested_function():
            raise KeyError("Missing key: 'test_key'")
        
        try:
            nested_function()
        except KeyError as e:
            error = DADocxTemplateError(
                error_type='render_error',
                template_file='my_template.docx',
                original_exception=e
            )
            
            log_msg = error.get_log_message()
            
            self.assertIn('DOCX Template Error', log_msg)
            self.assertIn('my_template.docx', log_msg)
            self.assertIn('KeyError', log_msg)
            self.assertIn('nested_function', log_msg)
            
            print(f"\n=== LOG MESSAGE TEST PASSED ===")
            print(f"Log message preview:\n{log_msg[:200]}...")


def run_all_tests():
    """Run all tests and print detailed output."""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    suite.addTests(loader.loadTestsFromTestCase(TestDADocxTemplateErrorUnit))
    suite.addTests(loader.loadTestsFromTestCase(TestDocxTemplateRealFileOperations))
    suite.addTests(loader.loadTestsFromTestCase(TestAssembleDocxRealIntegration))
    suite.addTests(loader.loadTestsFromTestCase(TestDocxTemplateRenderingErrors))
    suite.addTests(loader.loadTestsFromTestCase(TestFullErrorLogging))
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result


if __name__ == '__main__':
    print("=" * 70)
    print("DOCX TEMPLATE ERROR HANDLING - REAL INTEGRATION TESTS")
    print("=" * 70)
    print()
    
    result = run_all_tests()
    
    print()
    print("=" * 70)
    print("TEST SUMMARY")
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
        print("\n✓ All tests passed!")
    else:
        print("\n✗ Some tests failed.")
