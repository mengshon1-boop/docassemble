# do not pre-load
"""
Helper functions to create minimal DOCX templates for testing.
Uses python-docx to create .docx files with Jinja2 template variables.
"""
import os
import tempfile
from docx import Document
from docx.shared import Pt


def create_minimal_docx(output_path, content_text=""):
    """
    Create a minimal .docx file with the given content.
    """
    doc = Document()
    if content_text:
        paragraph = doc.add_paragraph(content_text)
        for run in paragraph.runs:
            run.font.size = Pt(12)
    doc.save(output_path)
    return output_path


def create_docx_with_variable(output_path, variable_name):
    """
    Create a .docx file containing a Jinja2 variable reference like {{ variable_name }}.
    """
    doc = Document()
    
    paragraph = doc.add_paragraph()
    run = paragraph.add_run("Hello, ")
    run.font.size = Pt(12)
    
    run = paragraph.add_run("{{ " + variable_name + " }}")
    run.font.size = Pt(12)
    
    run = paragraph.add_run("!")
    run.font.size = Pt(12)
    
    doc.save(output_path)
    return output_path


def create_docx_with_jinja2_syntax_error(output_path, error_type="unclosed_brace"):
    """
    Create a .docx file containing invalid Jinja2 syntax.
    """
    doc = Document()
    
    if error_type == "unclosed_brace":
        paragraph = doc.add_paragraph()
        run = paragraph.add_run("This has {{ unclosed ")
        run.font.size = Pt(12)
    elif error_type == "invalid_block":
        paragraph = doc.add_paragraph()
        run = paragraph.add_run("{% if true %}")
        run.font.size = Pt(12)
        paragraph = doc.add_paragraph()
        run = paragraph.add_run("Missing endif")
        run.font.size = Pt(12)
    elif error_type == "mismatched_braces":
        paragraph = doc.add_paragraph()
        run = paragraph.add_run("{{{ too_many_braces }}")
        run.font.size = Pt(12)
    
    doc.save(output_path)
    return output_path


def create_test_docx_templates(temp_dir):
    """
    Create all necessary test templates in the given directory.
    Returns a dictionary of template paths.
    """
    templates = {}
    
    templates['valid'] = os.path.join(temp_dir, "valid_template.docx")
    create_docx_with_variable(templates['valid'], "user_name")
    
    templates['undefined_var'] = os.path.join(temp_dir, "undefined_var_template.docx")
    create_docx_with_variable(templates['undefined_var'], "nonexistent_variable")
    
    templates['syntax_error'] = os.path.join(temp_dir, "syntax_error_template.docx")
    create_docx_with_jinja2_syntax_error(templates['syntax_error'], "unclosed_brace")
    
    templates['simple'] = os.path.join(temp_dir, "simple_template.docx")
    create_minimal_docx(templates['simple'], "This is a simple template.")
    
    return templates


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmpdir:
        templates = create_test_docx_templates(tmpdir)
        print("Created templates:")
        for name, path in templates.items():
            print(f"  {name}: {path}")
