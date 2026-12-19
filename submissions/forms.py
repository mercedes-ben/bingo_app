from django import forms

from .models import ChallengeSubmission
from challenges.models import Challenge
from accounts.models import Account

class ChallengeSubmissionAdminForm(forms.ModelForm):
    challenge = forms.ModelChoiceField(queryset=Challenge.objects.all())
    uploaded_by = forms.ModelChoiceField(queryset=Account.objects.filter(is_staff=False))

    class Meta:
        model = ChallengeSubmission
        fields = ['file', 'name']