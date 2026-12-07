import os
import tempfile
from unittest.mock import MagicMock, patch
from django.test import SimpleTestCase
from docx import Document

from analyzer.utils.extractors import extract_text_from_file


class ExtractorTests(SimpleTestCase):
    def test_txt_extraction_utf8_and_cp1252_fallback(self):
        with tempfile.NamedTemporaryFile(suffix='.txt', delete=False) as utf8_file:
            utf8_file.write('Jane Doe\nPython & Django Developer'.encode('utf-8'))
            utf8_path = utf8_file.name

        with tempfile.NamedTemporaryFile(suffix='.txt', delete=False) as cp_file:
            cp_file.write('Résumé — Senior Engineer'.encode('cp1252'))
            cp_path = cp_file.name

        try:
            self.assertEqual(extract_text_from_file(utf8_path), 'Jane Doe\nPython & Django Developer')
            self.assertIn('Senior Engineer', extract_text_from_file(cp_path))
        finally:
            os.remove(utf8_path)
            os.remove(cp_path)

    def test_docx_extraction_includes_paragraphs_and_tables(self):
        with tempfile.NamedTemporaryFile(suffix='.docx', delete=False) as tmp:
            docx_path = tmp.name

        try:
            doc = Document()
            doc.add_paragraph('John Smith')
            table = doc.add_table(rows=1, cols=2)
            table.rows[0].cells[0].text = 'Backend Skills'
            table.rows[0].cells[1].text = 'Python, PostgreSQL'
            doc.save(docx_path)

            extracted = extract_text_from_file(docx_path)
            self.assertIn('John Smith', extracted)
            self.assertIn('Backend Skills', extracted)
            self.assertIn('PostgreSQL', extracted)
        finally:
            os.remove(docx_path)

    @patch('analyzer.utils.extractors.pdf_extractor.PdfReader')
    def test_pdf_extraction(self, mock_reader):
        page = MagicMock()
        page.extract_text.return_value = 'Alice Johnson\nCloud Architect'
        mock_reader.return_value.pages = [page]

        extracted = extract_text_from_file('sample_resume.pdf')
        self.assertEqual(extracted, 'Alice Johnson\nCloud Architect')

    def test_unsupported_doc_extension_raises(self):
        with self.assertRaises(ValueError):
            extract_text_from_file('legacy_resume.doc')
