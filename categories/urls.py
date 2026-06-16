"""URL routes for categories."""

from django.urls import path

from categories.views import CategoryListCreateView

app_name = 'categories'

urlpatterns = [
    path('', CategoryListCreateView.as_view(), name='list-create'),
]
