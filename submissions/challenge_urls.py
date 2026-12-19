from django.urls import path

from . import views

app_name = 'submissions'

urlpatterns = [
    path('', views.ChallengeSubmissionsListView.as_view(), name='list'),
    path('upload/', views.UploadChallengeSubmissionView.as_view(), name='upload')
]