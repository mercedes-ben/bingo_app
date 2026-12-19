from django.contrib.auth.mixins import LoginRequiredMixin
from django.views import generic
from .models import Account, Team
from .forms import PasswordSetupForm, LoginForm
import django.contrib.auth.views as auth_views
from django.urls import reverse_lazy


class AccountListView(LoginRequiredMixin, generic.ListView):
    model = Account
    template_name = 'accounts_list.html'
    context_object_name = 'accounts_list'

    def get_queryset(self):
            return super().get_queryset().filter(is_staff=False)
    

class ProfileView(LoginRequiredMixin, generic.DetailView):
    model = Account
    template_name = 'profile.html'
    context_object_name = 'account'

    def get_queryset(self):
        # Trying to view staff accounts will show a 404. Can view your own staff account.
        queryset = super().get_queryset().filter(is_staff=False)
        return queryset.order_by('name')


class MyProfileView(LoginRequiredMixin, generic.UpdateView):
    model = Account
    template_name = 'profile.html'
    context_object_name = 'account'

    fields = ('profile_picture',)
    success_url = reverse_lazy('accounts:me')

    def get_object(self, queryset=None):
        return self.request.user

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['can_edit'] = True
        return context

    
class LoginView(auth_views.LoginView):
    authentication_form = LoginForm
    template_name='login.html'
    next_page = reverse_lazy('accounts:me')


class PasswordSetupView(auth_views.PasswordResetConfirmView):
    form_class = PasswordSetupForm
    template_name = 'password_setup.html'
    success_url = reverse_lazy('accounts:me')
    title = 'Set your password'

    def get_user(self, uid):
        user = super().get_user(uid)

        if user is None or user.is_active:
            return None
        return user

class TeamView(generic.DetailView):
    model = Team
    template_name = 'team.html'
    context_object_name = 'team'