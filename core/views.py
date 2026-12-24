from django.contrib.auth.mixins import LoginRequiredMixin
from django.views import generic


class Index(generic.TemplateView):
    template_name = 'index.html'