from django.urls import path
from django.views import generic

from . import views

app_name = 'core'

urlpatterns = [
    path('', views.Index.as_view(), name='index')
]