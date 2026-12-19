from django.urls import path

from . import views

app_name = 'submissions'

urlpatterns = [
    path('submissions/', views.SubmissionsListViewBase.as_view(), name='list')
]