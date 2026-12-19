from django.contrib.auth.mixins import LoginRequiredMixin
from django.views import generic

from .models import Grid, Challenge

class GridListView(LoginRequiredMixin, generic.ListView):
    model = Grid
    template_name = 'grids_list.html'
    context_object_name = 'grids_list'

    def get_queryset(self):
        return super().get_queryset().filter(available=True)

class GridView(LoginRequiredMixin, generic.DetailView):
    model = Grid
    template_name = 'grid.html'
    context_object_name = 'grid'
    slug_field = 'code'
    slug_url_kwarg = 'code'

    def get_context_data(self, **kwargs):
        grid = self.object

        challenge_dict = {(challenge.row - 1, challenge.column - 1): challenge for challenge in grid.challenges.all()}

        challenge_matrix = [[challenge_dict.get((row, column)) for column in range(grid.columns)] for row in range(grid.rows)]

        context = super().get_context_data()
        context['challenge_matrix'] = challenge_matrix
        return context

    def get_queryset(self):
            return super().get_queryset().filter(available=True)


class ChallengeView(LoginRequiredMixin, generic.DetailView):
    model = Challenge
    template_name = 'challenge.html'
    context_object_name = 'challenge'
    slug_field = 'code'
    slug_url_kwarg = 'code'

    def get_queryset(self):
            return super().get_queryset().filter(grid__available=True)