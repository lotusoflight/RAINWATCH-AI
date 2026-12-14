from django.urls import path
from .views import FloodPredictionListCreateView

urlpatterns = [
    path('', FloodPredictionListCreateView.as_view(), name='flood-list-create'),
]
