from django.urls import path
from .views import StockHomeListView, StockChartDataView

urlpatterns = [
    path('home/', StockHomeListView.as_view(), name='stock-home-list'),
    path('<str:stock_id>/chart/', StockChartDataView.as_view(), name='stock-chart'),
]