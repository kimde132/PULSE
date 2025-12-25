"""
Interventions HTTP URLs (Report API)
"""

from django.urls import path
from modules.interventions.http.views import PortfolioReportView

urlpatterns = [
    path("", PortfolioReportView.as_view(), name="portfolio-report"),
]
