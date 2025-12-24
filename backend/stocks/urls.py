from django.urls import path
from .views import StockHomeListView, StockChartDataView
from . import views

urlpatterns = [
    path('home/', StockHomeListView.as_view(), name='stock-home-list'),
    path('<str:stock_id>/chart/', StockChartDataView.as_view(), name='stock-chart'),
    path("<str:stock_id>/news/", views.stock_news, name="stock-news"),
]