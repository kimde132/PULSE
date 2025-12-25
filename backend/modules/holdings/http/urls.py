"""
Holdings HTTP URLs
"""

from django.urls import path
from modules.holdings.http import views

urlpatterns = [
    path('portfolio/', views.portfolio_list, name='portfolio_list'),
    path('portfolio/<int:pk>/', views.portfolio_detail, name='portfolio_detail'),
]

