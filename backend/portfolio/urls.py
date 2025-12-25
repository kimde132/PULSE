from django.urls import path
from . import views

app_name = 'portfolio'

urlpatterns = [
    path('analyze/', views.analyze_portfolio, name='analyze_portfolio'),
    path('analyze-stock/', views.analyze_stock, name='analyze_stock'),
    path('ask/', views.ask_question, name='ask_question'),
]

