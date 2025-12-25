from django.urls import path

from modules.sentiment.http.views import market_temperature_summary

urlpatterns = [
    path("temperature/", market_temperature_summary, name="market-temperature-summary"),
]
