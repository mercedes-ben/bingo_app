from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse

from bingo_app.utils import SiteLinkMixin

from . import models
from .forms import ChallengeSubmissionAdminForm

@admin.register(models.SubmissionBase)
class SubmissionAdminBase(SiteLinkMixin, admin.ModelAdmin):
    list_display = ['name', 'team_link', 'uploader', 'uploaded_at', 'site_link']
    list_display_links = ['name']
    list_filter = ['uploaded_by']
    readonly_fields = ['uploaded_at']

    @admin.display(description='Team', ordering='team_name')
    def team_link(self, obj):
        team = obj.team
        if team is None:
            return None

        url = reverse('admin:accounts_team_change', args=[team.pk])
        return format_html("<a href='{}'>{}</a>", url, team.team_name)
    
    @admin.display(description='Uploaded by', ordering='name')
    def uploader(self, obj):
        account = obj.uploaded_by
        if not account:
            return None

        url = reverse('admin:accounts_account_change', args=[account.pk])
        return format_html("<a href='{}'>{}</a>", url, account.name)

    def get_queryset(self, request):
        return super().get_queryset(request).filter(challengesubmission__isnull=True)

@admin.register(models.ChallengeSubmission)
class ChallengeSubmissionAdmin(SubmissionAdminBase):
    list_display = SubmissionAdminBase.list_display.copy()
    list_display.insert(2, 'challenge')
    list_filter = SubmissionAdminBase.list_filter.copy() + ['team_challenge__challenge']
    form = ChallengeSubmissionAdminForm

    @admin.display(description='Challenge', ordering='team_challenge__challenge__code')
    def challenge(self, obj):
        challenge = obj.team_challenge.challenge
        if not challenge:
            return None

        url = reverse('admin:challenges_challenge_change', args=[challenge.pk])
        return format_html("<a href='{}'>{}</a>", url, challenge.code)

    def get_queryset(self, request):
        return admin.ModelAdmin.get_queryset(self, request)

    def save_model(self, request, obj, form, change):
        team = form.cleaned_data['uploaded_by'].membership.team
        obj.set_team_challenge(team, form.cleaned_data['challenge'])
        super().save_model(request, obj, form, change)