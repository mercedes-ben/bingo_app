from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse

from . import models
from .forms import ChallengeSubmissionAdminForm


@admin.register(models.ChallengeSubmission)
class ChallengeSubmissionAdmin(admin.ModelAdmin):
    list_display = ['name', 'team', 'challenge', 'uploader', 'uploaded_at']
    list_display_links = ['name']
    list_filter = ['team_challenge__team', 'team_challenge__challenge', 'uploaded_by']
    form = ChallengeSubmissionAdminForm
    readonly_fields = ['uploaded_at']

    @admin.display(description='Team')
    def team(self, obj):
        team = getattr(obj, 'uploaded_by__team', None)
        if not team:
            return None

        url = reverse('admin:accounts_team_change', args=[team.pk])
        return format_html("<a href='{}'>{}</a>", url, team.team_name)

    @admin.display(description='Challenge')
    def challenge(self, obj):
        challenge = getattr(obj, 'challenge', None)
        if not challenge:
            return None

        url = reverse('admin:challenges_challenge_change', args=[challenge.pk])
        return format_html("<a href='{}'>{}</a>", url, challenge.code)

    @admin.display(description='Uploaded by')
    def uploader(self, obj):
        account = getattr(obj, 'uploaded_by', None)
        if not account:
            return None

        url = reverse('admin:accounts_account_change', args=[account.pk])
        return format_html("<a href='{}'>{}</a>", url, account.name)

    def save_model(self, request, obj, form, change):
        team = form.cleaned_data['uploaded_by'].membership.team
        obj.set_team_challenge(team, form.cleaned_data['challenge'])
        super().save_model(request, obj, form, change)