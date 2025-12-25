from django.urls import path
from .views import StockHomeListView, StockChartDataView
from . import views

from market_temperature.views import (
    stock_temperature_daily,
    stock_temperature_series,
)

urlpatterns = [
    path('home/', StockHomeListView.as_view(), name='stock-home-list'),
    path('<str:stock_id>/chart/', StockChartDataView.as_view(), name='stock-chart'),
    path("<str:stock_id>/news/", views.stock_news, name="stock-news"),
    path('search/', views.stock_search, name='stock-search'),       # 검색
    path('portfolio/', views.portfolio_list, name='portfolio_list'),
    path('portfolio/<int:pk>/', views.portfolio_detail, name='portfolio_detail'),
    path('watchlist/', views.add_watchlist, name='add-watchlist'),
    path("<str:stock_id>/temperature/", stock_temperature_daily, name="stock-temperature-daily"),
    path("<str:stock_id>/temperature/series/", stock_temperature_series, name="stock-temperature-series"),
]