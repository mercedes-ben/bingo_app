from django.db import models
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator

from accounts.models import Account, Team
from challenges.models import Challenge


def upload_to(instance, filename):
    if not filename:
        raise ValidationError('filename required')

    path = f'submissions/{instance.team.team_name}/'
    
    if isinstance(instance, ChallengeSubmission):
        path += f'challenges/{instance.team_challenge.challenge.code}/'

    path += f'{filename}'
    return path


class TeamChallenge(models.Model):
    team = models.ForeignKey(Team, on_delete=models.PROTECT, related_name='challenge_intermed')
    challenge = models.ForeignKey(Challenge, on_delete=models.PROTECT, related_name='team_intermed')
    submitted = models.BooleanField(default=False)
    points = models.FloatField(default=0, validators=[MinValueValidator(0)])
    bonus_points =models.FloatField(default=0, validators=[MinValueValidator(0)])
    
    class Meta:
        constraints = [models.UniqueConstraint(fields=('team', 'challenge'), name='unique_team_challenge')]

class SubmissionBase(models.Model):
    file = models.FileField(upload_to=upload_to)
    name = models.TextField(max_length=100)
    uploaded_by = models.ForeignKey(Account, on_delete=models.PROTECT, related_name='submissions')
    team = models.ForeignKey(Team, on_delete=models.PROTECT, related_name='submissions')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def get_absolute_url(self):
        return self.file.url

    class Meta:
        verbose_name = 'General submission'

class ChallengeSubmission(SubmissionBase):
    team_challenge = models.ForeignKey(TeamChallenge, on_delete=models.PROTECT, related_name='submission')

    def set_team_challenge(self, team, challenge):
        self.team_challenge, _ = TeamChallenge.objects.get_or_create(team=team, challenge=challenge)

    class Meta:
        verbose_name = 'Challenge submission'