# do not pre-load
import unittest
import os
import tempfile
import shutil
from unittest.mock import MagicMock, patch

from jinja2.exceptions import TemplateError, TemplateNotFound, TemplateSyntaxError, UndefinedError

from docassemble.base.error import DADocxTemplateError


class TestDADocxTemplateError(unittest.TestCase):
    """Test cases for DADocxTemplateError class."""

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

    def test_error_creation_syntax_error(self):
        """Test creating error for Jinja2 syntax error."""
        original_error = TemplateSyntaxError("expected token 'end of print statement', got '}'", 10)
        
        error = DADocxTemplateError(
            error_type='syntax_error',
            template_file=self.template_name,
            original_exception=original_error,
            context={'line_number': 10}
        )
        
        self.assertEqual(error.error_type, 'syntax_error')
        self.assertIn('【Jinja2语法错误】', str(error))
        self.assertIn('行号: 10', str(error))

    def test_error_creation_render_error(self):
        """Test creating error for general render error."""
        original_error = TemplateError("Some rendering error occurred")
        
        error = DADocxTemplateError(
            error_type='render_error',
            template_file=self.template_name,
            original_exception=original_error
        )
        
        self.assertEqual(error.error_type, 'render_error')
        self.assertIn('【模板渲染失败】', str(error))

    def test_get_log_message(self):
        """Test that log message contains all necessary information."""
        original_error = UndefinedError("'test_var' is undefined")
        
        error = DADocxTemplateError(
            error_type='variable_undefined',
            template_file=self.template_name,
            original_exception=original_error,
            context={'variable_name': 'test_var'}
        )
        
        log_msg = error.get_log_message()
        self.assertIn('DOCX Template Error', log_msg)
        self.assertIn('variable_undefined', log_msg)
        self.assertIn(self.template_name, log_msg)
        self.assertIn('UndefinedError', log_msg)
        self.assertIn('test_var', log_msg)

    def test_original_error_type(self):
        """Test original_error_type property."""
        original_error = TemplateSyntaxError("syntax error", 1)
        error = DADocxTemplateError(
            error_type='syntax_error',
            template_file='test.docx',
            original_exception=original_error
        )
        self.assertEqual(error.original_error_type, 'TemplateSyntaxError')
        
        error_no_original = DADocxTemplateError(
            error_type='file_not_found',
            template_file='test.docx'
        )
        self.assertIsNone(error_no_original.original_error_type)

    def test_docx_context_in_error(self):
        """Test that docx_context is included in error message."""
        docx_context = ['Line 1: {{ some_var }}', 'Line 2: text', 'Line 3: {{ another_var }}']
        
        error = DADocxTemplateError(
            error_type='syntax_error',
            template_file='test.docx',
            context={'docx_context': docx_context}
        )
        
        error_str = str(error)
        self.assertIn('相关上下文', error_str)
        for line in docx_context:
            self.assertIn(line, error_str)

    def test_full_traceback_property(self):
        """Test full_traceback property."""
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


class TestClassifyDocxError(unittest.TestCase):
    """Test cases for error classification functions."""

    def setUp(self):
        self.template_file = 'test_template.docx'

    def test_classify_template_not_found(self):
        """Test classification of TemplateNotFound errors."""
        from docassemble.base.util import _classify_docx_error
        
        error = TemplateNotFound('template.docx')
        error_type, template_name, message, context = _classify_docx_error(error, self.template_file)
        
        self.assertEqual(error_type, 'file_not_found')
        self.assertEqual(template_name, 'test_template.docx')
        self.assertIsNotNone(message)
        self.assertIn('模板文件', message)

    def test_classify_template_syntax_error(self):
        """Test classification of TemplateSyntaxError errors."""
        from docassemble.base.util import _classify_docx_error
        
        error = TemplateSyntaxError("expected token", 5)
        error_type, template_name, message, context = _classify_docx_error(error, self.template_file)
        
        self.assertEqual(error_type, 'syntax_error')
        self.assertIn('语法错误', message)
        self.assertEqual(context.get('line_number'), 5)

    def test_classify_undefined_error(self):
        """Test classification of UndefinedError errors."""
        from docassemble.base.util import _classify_docx_error
        
        error = UndefinedError("'my_variable' is undefined")
        error_type, template_name, message, context = _classify_docx_error(error, self.template_file)
        
        self.assertEqual(error_type, 'variable_undefined')
        self.assertIn('未定义的变量', message)
        self.assertEqual(context.get('variable_name'), 'my_variable')

    def test_classify_generic_template_error(self):
        """Test classification of generic TemplateError errors."""
        from docassemble.base.util import _classify_docx_error
        
        error = TemplateError("Some generic template error")
        error_type, template_name, message, context = _classify_docx_error(error, self.template_file)
        
        self.assertEqual(error_type, 'render_error')
        self.assertIn('渲染过程中发生错误', message)

    def test_classify_error_with_none_template(self):
        """Test classification when template file is None."""
        from docassemble.base.util import _classify_docx_error
        
        error = TemplateError("test")
        error_type, template_name, message, context = _classify_docx_error(error, None)
        
        self.assertEqual(template_name, 'unknown')


class TestAssembleDocxErrorHandling(unittest.TestCase):
    """Test cases for assemble_docx error handling."""

    def setUp(self):
        self.test_dir = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_assemble_docx_file_not_found(self):
        """Test that assemble_docx raises DADocxTemplateError for non-existent file."""
        from docassemble.base.error import DADocxTemplateError
        from docassemble.base.util import assemble_docx
        
        non_existent_file = os.path.join(self.test_dir, 'non_existent.docx')
        
        with self.assertRaises(DADocxTemplateError) as context:
            assemble_docx(non_existent_file)
        
        self.assertEqual(context.exception.error_type, 'file_not_found')
        self.assertIn('non_existent.docx', context.exception.template_file)
        self.assertIn('模板文件不存在', str(context.exception))

    def test_assemble_docx_invalid_format(self):
        """Test that assemble_docx raises DAError for invalid output format."""
        from docassemble.base.error import DAError
        from docassemble.base.util import assemble_docx
        
        with tempfile.NamedTemporaryFile(suffix='.docx', delete=False) as f:
            template_path = f.name
        
        try:
            with self.assertRaises(DAError) as context:
                assemble_docx(template_path, output_format='invalid_format')
            
            self.assertIn('invalid output format', str(context.exception))
        finally:
            os.unlink(template_path)


if __name__ == '__main__':
    unittest.main()
