import io
import unittest
import zipfile
from unittest.mock import patch

from docx import Document

from backend.services.resume_parser import validate_file


class ResumeParserValidationTests(unittest.TestCase):
    def test_accepts_docx_when_magic_returns_generic_binary_type(self):
        data = io.BytesIO()
        document = Document()
        document.add_paragraph('Sample resume')
        document.save(data)

        with patch(
            'backend.services.resume_parser.magic.from_buffer',
            return_value='application/octet-stream',
        ):
            valid, error, file_type = validate_file(data.getvalue(), 'resume.docx')

        self.assertTrue(valid, error)
        self.assertEqual(file_type, 'docx')

    def test_rejects_non_docx_zip_when_magic_returns_generic_binary_type(self):
        data = io.BytesIO()
        with zipfile.ZipFile(data, 'w') as archive:
            archive.writestr('readme.txt', 'not a resume')

        with patch(
            'backend.services.resume_parser.magic.from_buffer',
            return_value='application/octet-stream',
        ):
            valid, error, file_type = validate_file(data.getvalue(), 'resume.docx')

        self.assertFalse(valid)
        self.assertIn('Unsupported file type', error)
        self.assertIsNone(file_type)


if __name__ == '__main__':
    unittest.main()
