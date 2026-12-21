from django.urls import path

from . import views

app_name = 'submissions'

urlpatterns = [
    path('submissions/', views.SubmissionsListView.as_view(scope='all'), name='all'),
    path('teams/<int:pk>/submissions/', views.SubmissionsListView.as_view(scope='team'), name='team_submissions'),
    path('profiles/<int:pk>/submissions/', views.SubmissionsListView.as_view(scope='account'), name='account_submissions'),
    path('challenges/<str:code>/submissions', views.SubmissionsListView.as_view(scope='challenge'), name='challenge_submissions'),
    path('challenges/<str:code>/submissions/upload/', views.UploadChallengeSubmissionView.as_view(), name='challenge_submission_upload')
]