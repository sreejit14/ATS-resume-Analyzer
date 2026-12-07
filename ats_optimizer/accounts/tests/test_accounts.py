from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from accounts.models import UserProfile
from analyzer.models import JobPosting, ResumeAnalysis

User = get_user_model()


class AccountsAuthAndProfileTests(TestCase):
    def test_register_creates_profile_and_logs_in(self):
        response = self.client.post(
            reverse('accounts:register'),
            data={
                'username': 'alice_dev',
                'email': 'alice@example.com',
                'first_name': 'Alice',
                'last_name': 'Dev',
                'password1': 'StrongPass!2026',
                'password2': 'StrongPass!2026',
            },
        )
        self.assertRedirects(response, reverse('analyzer:upload'))
        user = User.objects.get(username='alice_dev')
        self.assertTrue(UserProfile.objects.filter(user=user).exists())
        self.assertEqual(int(self.client.session['_auth_user_id']), user.id)

    def test_login_profile_update_and_clear_history_isolation(self):
        user_a = User.objects.create_user(username='user_a', password='StrongPass!2026', email='a@example.com')
        user_b = User.objects.create_user(username='user_b', password='StrongPass!2026', email='b@example.com')

        job_a = JobPosting.objects.create(user=user_a, title='Dev A', company='Co A', description='D' * 60)
        job_b = JobPosting.objects.create(user=user_b, title='Dev B', company='Co B', description='D' * 60)
        ResumeAnalysis.objects.create(
            user=user_a, job_posting=job_a, resume_file='resumes/a.txt',
            ats_score=80.0, semantic_similarity=70.0, matching_keywords=[], missing_keywords=[], status='completed',
        )
        ResumeAnalysis.objects.create(
            user=user_b, job_posting=job_b, resume_file='resumes/b.txt',
            ats_score=65.0, semantic_similarity=55.0, matching_keywords=[], missing_keywords=[], status='completed',
        )

        login_resp = self.client.post(
            reverse('accounts:login'),
            data={'username': 'user_a', 'password': 'StrongPass!2026'},
        )
        self.assertRedirects(login_resp, reverse('analyzer:upload'))

        profile_resp = self.client.post(
            reverse('accounts:profile'),
            data={
                'first_name': 'User',
                'last_name': 'Alpha',
                'email': 'alpha@example.com',
                'target_role': 'Backend Engineer',
                'bio': 'Python developer',
            },
            follow=True,
        )
        self.assertEqual(profile_resp.status_code, 200)
        user_a.refresh_from_db()
        self.assertEqual(user_a.profile.target_role, 'Backend Engineer')

        clear_resp = self.client.post(reverse('accounts:clear_history'), follow=True)
        self.assertEqual(clear_resp.status_code, 200)
        self.assertEqual(ResumeAnalysis.objects.filter(user=user_a).count(), 0)
        self.assertEqual(JobPosting.objects.filter(user=user_a).count(), 0)
        self.assertEqual(ResumeAnalysis.objects.filter(user=user_b).count(), 1)
