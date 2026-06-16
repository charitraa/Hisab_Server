"""URL routes for categories."""

from django.urls import path

from categories.views import CategoryDetailView, CategoryListCreateView

app_name = 'categories'

urlpatterns = [
    path('', CategoryListCreateView.as_view(), name='list-create'),
    path('<int:category_id>/', CategoryDetailView.as_view(), name='detail'),
]
