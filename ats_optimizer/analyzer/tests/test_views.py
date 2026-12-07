import shutil
import tempfile
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from analyzer.models import JobPosting, ResumeAnalysis

User = get_user_model()


class ViewIntegrationTests(TestCase):
    VALID_JD = (
        'Looking for a Python and Django software engineer with PostgreSQL, Docker, '
        'CI/CD, and scikit-learn experience to build scalable web applications.'
    )

    def setUp(self):
        self.temp_media = tempfile.mkdtemp()
        self.user = User.objects.create_user(
            username='tester',
            email='tester@example.com',
            password='StrongPassword!2026',
        )
        self.other_user = User.objects.create_user(
            username='other',
            email='other@example.com',
            password='StrongPassword!2026',
        )

    def tearDown(self):
        shutil.rmtree(self.temp_media, ignore_errors=True)

    def test_home_and_health_endpoints_public(self):
        home_resp = self.client.get(reverse('analyzer:home'))
        self.assertEqual(home_resp.status_code, 200)
        self.assertContains(home_resp, 'Optimize Your Resume for ATS')

        health_resp = self.client.get(reverse('analyzer:health'))
        self.assertEqual(health_resp.status_code, 200)
        self.assertEqual(health_resp.json(), {'status': 'ok'})

    def test_protected_pages_require_login(self):
        for route in ('analyzer:upload', 'analyzer:results', 'analyzer:history'):
            resp = self.client.get(reverse(route))
            self.assertEqual(resp.status_code, 302)
            self.assertIn(reverse('accounts:login'), resp.url)

    def test_upload_creates_user_scoped_analysis_and_renders_results(self):
        self.client.force_login(self.user)
        with override_settings(MEDIA_ROOT=self.temp_media):
            resume = SimpleUploadedFile(
                'candidate_resume.txt',
                (
                    b'Alex Morgan\nalex.morgan@example.com\n+1 555 234 5678\n'
                    b'Senior Python Developer with Django, PostgreSQL, and Docker skills.'
                ),
                content_type='text/plain',
            )
            response = self.client.post(
                reverse('analyzer:upload'),
                data={
                    'job_title': 'Python Engineer',
                    'company_name': 'TechNova',
                    'job_description': self.VALID_JD,
                    'resume_file': resume,
                },
                follow=True,
            )

        self.assertEqual(response.status_code, 200)
        analysis = ResumeAnalysis.objects.get()
        self.assertEqual(analysis.user, self.user)
        self.assertContains(response, 'Analysis Complete')
        self.assertContains(response, 'Matching Keywords')
        self.assertContains(response, 'alex.morgan@example.com')

        # Another user cannot access this analysis
        self.client.force_login(self.other_user)
        forbidden_resp = self.client.get(
            reverse('analyzer:results_detail', args=[analysis.id]),
            follow=True,
        )
        self.assertContains(forbidden_resp, 'could not be found')

    def test_history_filtering_isolation_and_delete(self):
        self.client.force_login(self.user)
        job_high = JobPosting.objects.create(
            user=self.user, title='Backend Python Engineer', company='Alpha Inc', description=self.VALID_JD,
        )
        job_low = JobPosting.objects.create(
            user=self.user, title='Graphic Designer', company='Beta Studio', description=self.VALID_JD,
        )
        job_other = JobPosting.objects.create(
            user=self.other_user, title='Hidden Role', company='Secret Co', description=self.VALID_JD,
        )
        analysis_high = ResumeAnalysis.objects.create(
            user=self.user, job_posting=job_high, resume_file='resumes/a.txt',
            ats_score=85.0, semantic_similarity=75.0, matching_keywords=['python'],
            missing_keywords=[], applicant_name='Sam Lee', status='completed',
        )
        ResumeAnalysis.objects.create(
            user=self.user, job_posting=job_low, resume_file='resumes/b.txt',
            ats_score=42.0, semantic_similarity=30.0, matching_keywords=[],
            missing_keywords=['python'], applicant_name='Jordan Ray', status='completed',
        )
        ResumeAnalysis.objects.create(
            user=self.other_user, job_posting=job_other, resume_file='resumes/c.txt',
            ats_score=90.0, semantic_similarity=80.0, matching_keywords=['python'],
            missing_keywords=[], applicant_name='Other User', status='completed',
        )

        resp_high = self.client.get(reverse('analyzer:history'), {'score': 'high'})
        self.assertContains(resp_high, 'Backend Python Engineer')
        self.assertNotContains(resp_high, 'Graphic Designer')
        self.assertNotContains(resp_high, 'Hidden Role')

        resp_search = self.client.get(reverse('analyzer:history'), {'q': 'Beta'})
        self.assertContains(resp_search, 'Graphic Designer')
        self.assertNotContains(resp_search, 'Backend Python Engineer')

        del_resp = self.client.post(reverse('analyzer:delete_analysis', args=[analysis_high.id]))
        self.assertRedirects(del_resp, reverse('analyzer:history'))
        self.assertFalse(ResumeAnalysis.objects.filter(id=analysis_high.id).exists())

    def test_api_analyze_endpoint(self):
        doc_resp = self.client.get(reverse('analyzer:api_analyze'))
        self.assertEqual(doc_resp.status_code, 200)

        bad_resp = self.client.post(reverse('analyzer:api_analyze'), data={'job_description': 'short'})
        self.assertEqual(bad_resp.status_code, 400)

        resume = SimpleUploadedFile(
            'api_resume.txt',
            b'Jane Doe\njane@example.com\nPython, Django, Docker, PostgreSQL engineer.',
            content_type='text/plain',
        )
        ok_resp = self.client.post(
            reverse('analyzer:api_analyze'),
            data={'resume_file': resume, 'job_description': self.VALID_JD},
        )
        self.assertEqual(ok_resp.status_code, 200)
        payload = ok_resp.json()
        self.assertTrue(payload['success'])
        self.assertIn('ats_score', payload['data'])
        self.assertIn('python', payload['data']['matching_keywords'])
