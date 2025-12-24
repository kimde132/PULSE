# apps/news/api/urls.py
from django.urls import path
from .views import search_news

urlpatterns = [
    path("search/", search_news, name="news-search"),
]
