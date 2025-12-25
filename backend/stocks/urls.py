from django.urls import path
from .views import StockHomeListView, StockChartDataView
from . import views

urlpatterns = [
    path('home/', StockHomeListView.as_view(), name='stock-home-list'),
    path('<str:stock_id>/chart/', StockChartDataView.as_view(), name='stock-chart'),
    path("<str:stock_id>/news/", views.stock_news, name="stock-news"),
    path("<str:stock_id>/comments/", views.stock_comments, name="stock-comments"),
    path('search/', views.stock_search, name='stock-search'),       # 검색
    path('portfolio/', views.portfolio_list, name='portfolio_list'),
    path('portfolio/<int:pk>/', views.portfolio_detail, name='portfolio_detail'),
    path('watchlist/', views.add_watchlist, name='add-watchlist'),
]