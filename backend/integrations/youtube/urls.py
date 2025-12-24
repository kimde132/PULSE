from django.urls import path
from .views import StockYoutubeListView

urlpatterns = [
    path('<str:stock_id>/', StockYoutubeListView.as_view(), name='stock-youtube-list'),
]