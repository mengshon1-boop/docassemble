"""Quick test to verify docassemble environment."""
import sys
import os

project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

print(f"Python version: {sys.version}")
print(f"Project root: {project_root}")
print()

print("=" * 60)
print("Testing imports...")
print("=" * 60)

try:
    from jinja2.exceptions import TemplateNotFound, TemplateSyntaxError, UndefinedError
    print("OK jinja2.exceptions imported successfully")
except ImportError as e:
    print(f"FAIL jinja2.exceptions import failed: {e}")

try:
    from docx import Document
    print("OK python-docx imported successfully")
except ImportError as e:
    print(f"FAIL python-docx import failed: {e}")

try:
    from docxtpl import DocxTemplate
    print("OK docxtpl imported successfully")
except ImportError as e:
    print(f"FAIL docxtpl import failed: {e}")

try:
    from docassemble.base.error import DADocxTemplateError, DAError
    print("OK docassemble.base.error imported successfully")
except ImportError as e:
    print(f"FAIL docassemble.base.error import failed: {e}")
    import traceback
    traceback.print_exc()

print()
print("=" * 60)
print("Testing test helper functions...")
print("=" * 60)

try:
    import tempfile
    from docassemble.base.test_docx_template_helper import create_test_docx_templates
    
    with tempfile.TemporaryDirectory() as tmpdir:
        templates = create_test_docx_templates(tmpdir)
        print(f"OK Created {len(templates)} test templates: {list(templates.keys())}")
        
        for name, path in templates.items():
            if os.path.exists(path):
                print(f"  OK {name}: {path}")
            else:
                print(f"  FAIL {name}: NOT FOUND at {path}")
        
        doc = Document(templates['valid'])
        paragraphs = [p.text for p in doc.paragraphs]
        print(f"  OK Valid template has {len(paragraphs)} paragraphs")
        print(f"    Paragraphs: {paragraphs}")
        
except Exception as e:
    print(f"FAIL Test helper failed: {e}")
    import traceback
    traceback.print_exc()

print()
print("=" * 60)
print("Quick test complete!")
print("=" * 60)
