from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase

from analyzer.forms import CombinedUploadForm


class FormValidationTests(SimpleTestCase):
    VALID_JD = (
        'We are hiring a backend Python and Django engineer experienced with REST APIs, '
        'PostgreSQL, Docker, and automated testing.'
    )

    def test_rejects_legacy_doc_extension(self):
        upload = SimpleUploadedFile('resume.doc', b'sample content', content_type='application/msword')
        form = CombinedUploadForm(
            data={
                'job_title': 'Backend Engineer',
                'company_name': 'Acme Corp',
                'job_description': self.VALID_JD,
            },
            files={'resume_file': upload},
        )
        self.assertFalse(form.is_valid())
        self.assertIn('resume_file', form.errors)

    def test_rejects_empty_file_and_short_description(self):
        upload = SimpleUploadedFile('resume.txt', b'', content_type='text/plain')
        form = CombinedUploadForm(
            data={
                'job_title': 'Backend Engineer',
                'company_name': 'Acme Corp',
                'job_description': 'Too short',
            },
            files={'resume_file': upload},
        )
        self.assertFalse(form.is_valid())
        self.assertIn('resume_file', form.errors)
        self.assertIn('job_description', form.errors)

    def test_accepts_valid_txt_upload(self):
        upload = SimpleUploadedFile('resume.txt', b'Python Django PostgreSQL developer', content_type='text/plain')
        form = CombinedUploadForm(
            data={
                'job_title': 'Backend Engineer',
                'company_name': 'Acme Corp',
                'job_description': self.VALID_JD,
            },
            files={'resume_file': upload},
        )
        self.assertTrue(form.is_valid())
