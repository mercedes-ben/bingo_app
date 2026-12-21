from django.contrib.auth.mixins import LoginRequiredMixin
from django.views import generic
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy

from .models import ChallengeSubmission, SubmissionBase
from challenges.models import Challenge
from accounts.models import Account, Team
from challenges.models import Challenge
from django.core.exceptions import ImproperlyConfigured

class SubmissionsListView(LoginRequiredMixin, generic.ListView):
    scope = None
    template_name = 'submissions_list.html'
    context_object_name = 'submissions_list'

    def get_queryset(self):
        model = SubmissionBase
        filters = {}

        match self.scope:
            case 'account':
                filters['uploaded_by'] = get_object_or_404(Account.objects.filter(is_staff=False), pk=self.kwargs['pk'])
            case 'team':
                filters['team'] = get_object_or_404(Team.objects.all(), pk=self.kwargs['pk'])
            case 'challenge':
                model = ChallengeSubmission
                filters['team_challenge__challenge'] = get_object_or_404(Challenge.objects.filter(grid__available=True), code=self.kwargs['code'])
                if not self.request.user.is_staff:
                    filters['team_challenge__team'] = self.request.user.membership.team
            case 'all':
                pass
            case _:
                raise ImproperlyConfigured('bad scope')

        return model.objects.filter(**filters)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['scope'] = self.scope
        return context
            


""" class SubmissionsListViewBase(LoginRequiredMixin, generic.ListView):
    model = SubmissionBase
    template_name = 'submissions_list.html'
    context_object_name = 'submissions_list'

class ChallengeSubmissionsListView(LoginRequiredMixin, generic.ListView):
    model = ChallengeSubmission
    template_name = 'submissions_list.html'
    context_object_name = 'submissions_list'

    def get_queryset(self):
        challenge = get_object_or_404(Challenge.objects.filter(grid__available=True), code=self.kwargs['code'])
        team = self.request.user.membership.team

        return super().get_queryset().filter(team_challenge__challenge=challenge, team_challenge__team=team) """


class UploadViewBase(LoginRequiredMixin, generic.CreateView):
    model = SubmissionBase
    template_name = 'upload.html'
    context_object_name = 'submission'
    fields = ['file', 'name']
    
    def form_valid(self, form):
        form.instance.uploaded_by = self.request.user
        form.instance.team = self.request.user.membership.team
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('submissions:all')

class UploadChallengeSubmissionView(UploadViewBase):
    model = ChallengeSubmission

    def form_valid(self, form):
        challenge = get_object_or_404(Challenge.objects.filter(grid__available=True), code=self.kwargs['code'])
        form.instance.team = self.request.user.membership.team
        form.instance.set_team_challenge(form.instance.team, challenge)
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('submissions:challenge_submissions', kwargs={'code': self.kwargs['code']})