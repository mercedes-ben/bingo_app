from django.urls import path

from . import views

app_name = 'accounts'

urlpatterns = [
    path('list/', views.AccountListView.as_view(), name='accounts_list'),
    path('profile/<int:pk>/', views.ProfileView.as_view(), name='profile'),
    path('profile/me', views.MyProfileView.as_view(), name='me'),
    path('login/', views.LoginView.as_view(), name='login'),
    path('password-setup/<uidb64>/<token>/', views.PasswordSetupView.as_view(), name='password_setup'),
    path('team/<int:pk>/', views.TeamView.as_view(), name='team')
]