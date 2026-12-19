from django.urls import path, include

from . import views

app_name = 'challenges'

urlpatterns = [
    path('grids/', views.GridListView.as_view(), name='grids_list'),
    path('grid/<str:code>/', views.GridView.as_view(), name='grid'),
    path('challenge/<str:code>/', views.ChallengeView.as_view(), name='challenge'),
    path('challenge/<str:code>/submissions/', include('submissions.challenge_urls'))
]