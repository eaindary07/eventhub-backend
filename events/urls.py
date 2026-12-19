from django.urls import path
from . import views

urlpatterns = [
    path("categories/", views.CategoryListView.as_view()),
    path("events/", views.EventListCreateView.as_view()),
    path("events/<int:pk>/", views.EventDetailView.as_view()),
]