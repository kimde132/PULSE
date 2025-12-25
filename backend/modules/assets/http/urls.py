"""
Assets HTTP URLs
"""

from django.urls import path
from modules.assets.http.views import StockHomeListView, StockChartDataView, stock_search, stock_news, add_watchlist
from modules.sentiment.http.views import (
    stock_temperature_daily,
    stock_temperature_series,
)

urlpatterns = [
    path('home/', StockHomeListView.as_view(), name='stock-home-list'),
    path('<str:stock_id>/chart/', StockChartDataView.as_view(), name='stock-chart'),
    path("<str:stock_id>/news/", stock_news, name="stock-news"),
    path('search/', stock_search, name='stock-search'),
    path('watchlist/', add_watchlist, name='add-watchlist'),
    path("<str:stock_id>/temperature/", stock_temperature_daily, name="stock-temperature-daily"),
    path("<str:stock_id>/temperature/series/", stock_temperature_series, name="stock-temperature-series"),
    # Note: Portfolio CRUD는 holdings 모듈로 이동됨
]
