from tempfile import TemporaryDirectory

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from accounts.models import Account, Team, TeamMembership
from challenges.models import Challenge, Grid
from .models import ChallengeSubmission, SubmissionBase, TeamChallenge


class SubmissionTestCase(TestCase):
    def setUp(self):
        self.media_directory = TemporaryDirectory()
        self.addCleanup(self.media_directory.cleanup)
        self.settings_override = override_settings(
            MEDIA_ROOT=self.media_directory.name
        )
        self.settings_override.enable()
        self.addCleanup(self.settings_override.disable)

        self.account = Account.objects.create_user(
            name="Alice Example",
            phone_number="+442079460018",
        )
        self.account.is_active = True
        self.account.save(update_fields=['is_active'])
        self.team = Team.objects.create(team_name='Example Team')
        TeamMembership.objects.create(account=self.account, team=self.team)

        self.grid = Grid.objects.create(
            code='ANY',
            name='Any',
            columns=2,
            rows=2,
            available=True,
        )
        self.challenge = Challenge.objects.create(
            grid=self.grid,
            row=1,
            column=1,
            name='Challenge',
        )
        self.client.force_login(self.account)

    def uploaded_file(self, name='evidence.jpg'):
        return SimpleUploadedFile(
            name,
            b'file-content',
            content_type='image/jpeg',
        )


class SubmissionModelTests(SubmissionTestCase):
    def test_general_submission_upload_path_omits_challenge_directory(self):
        submission = SubmissionBase.objects.create(
            file=self.uploaded_file(),
            name='General evidence',
            uploaded_by=self.account,
            team=self.team,
        )

        self.assertEqual(
            submission.file.name,
            'submissions/Example Team/evidence.jpg',
        )

    def test_challenge_submission_upload_path_includes_challenge_code(self):
        team_challenge = TeamChallenge.objects.create(
            team=self.team,
            challenge=self.challenge,
        )
        submission = ChallengeSubmission.objects.create(
            file=self.uploaded_file(),
            name='Challenge evidence',
            uploaded_by=self.account,
            team=self.team,
            team_challenge=team_challenge,
        )

        self.assertEqual(
            submission.file.name,
            'submissions/Example Team/challenges/ANY-A1/evidence.jpg',
        )


class SubmissionViewTests(SubmissionTestCase):
    def create_general_submission(self):
        return SubmissionBase.objects.create(
            file=self.uploaded_file(),
            name='General evidence',
            uploaded_by=self.account,
            team=self.team,
        )

    def create_challenge_submission(self, team=None):
        team = team or self.team
        team_challenge, _ = TeamChallenge.objects.get_or_create(
            team=team,
            challenge=self.challenge,
        )
        return ChallengeSubmission.objects.create(
            file=self.uploaded_file(),
            name='Challenge evidence',
            uploaded_by=self.account,
            team=team,
            team_challenge=team_challenge,
        )

    def test_all_scope_lists_general_and_challenge_submissions(self):
        general = self.create_general_submission()
        challenge = self.create_challenge_submission()

        response = self.client.get(reverse('submissions:all'))

        self.assertEqual(response.status_code, 200)
        self.assertIn(general, response.context['submissions_list'])
        self.assertIn(challenge, response.context['submissions_list'])

    def test_account_scope_lists_account_submissions(self):
        submission = self.create_general_submission()

        response = self.client.get(
            reverse(
                'submissions:account_submissions',
                kwargs={'pk': self.account.pk},
            )
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(submission, response.context['submissions_list'])

    def test_me_scope_lists_current_account_submissions(self):
        submission = self.create_general_submission()

        response = self.client.get(reverse('submissions:my_submissions'))

        self.assertEqual(response.status_code, 200)
        self.assertIn(submission, response.context['submissions_list'])

    def test_team_scope_lists_team_submissions(self):
        submission = self.create_general_submission()

        response = self.client.get(
            reverse(
                'submissions:team_submissions',
                kwargs={'pk': self.team.pk},
            )
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(submission, response.context['submissions_list'])

    def test_challenge_scope_lists_only_current_team_submissions(self):
        own_submission = self.create_challenge_submission()
        other_team = Team.objects.create(team_name='Other Team')
        other_submission = self.create_challenge_submission(team=other_team)

        response = self.client.get(
            reverse(
                'submissions:challenge_submissions',
                kwargs={'code': self.challenge.code},
            )
        )

        submissions = response.context['submissions_list']
        self.assertEqual(response.status_code, 200)
        self.assertIn(own_submission, submissions)
        self.assertNotIn(other_submission, submissions)

    def test_general_upload_creates_submission_base(self):
        response = self.client.post(
            reverse('submissions:general_upload'),
            {
                'name': 'General evidence',
                'file': self.uploaded_file(),
            },
        )

        self.assertEqual(response.status_code, 302)
        submission = SubmissionBase.objects.get(name='General evidence')
        self.assertEqual(submission.uploaded_by, self.account)
        self.assertEqual(submission.team, self.team)

    def test_challenge_upload_creates_team_challenge_and_submission(self):
        response = self.client.post(
            reverse(
                'submissions:challenge_upload',
                kwargs={'code': self.challenge.code},
            ),
            {
                'name': 'Challenge evidence',
                'file': self.uploaded_file(),
            },
        )

        self.assertEqual(response.status_code, 302)
        submission = ChallengeSubmission.objects.get(name='Challenge evidence')
        self.assertEqual(submission.team_challenge.team, self.team)
        self.assertEqual(submission.team_challenge.challenge, self.challenge)
