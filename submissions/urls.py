from django.urls import path
from django.views.generic import RedirectView

from . import views

app_name = 'submissions'

urlpatterns = [
    path('submissions/', views.SubmissionsListView.as_view(scope='all'), name='all'),
    path('teams/<int:pk>/submissions/', views.SubmissionsListView.as_view(scope='team'), name='team_submissions'),
    path('profiles/<int:pk>/submissions/', views.SubmissionsListView.as_view(scope='account'), name='account_submissions'),
    path('profiles/me/submissions/', views.SubmissionsListView.as_view(scope='me'), name='my_submissions'),
    path('challenges/<str:code>/submissions/', views.SubmissionsListView.as_view(scope='challenge'), name='challenge_submissions'),
    path('challenges/<str:code>/submissions/upload/', views.UploadView.as_view(scope='challenge'), name='challenge_upload'),
    path('submissions/upload/', views.UploadView.as_view(scope='general'), name='general_upload'),
    path('profiles/me/submissions/upload/', RedirectView.as_view(pattern_name='submissions:general_upload'))
]