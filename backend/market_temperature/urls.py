from django.urls import path

from market_temperature.views import market_temperature_summary

urlpatterns = [
    path("temperature/", market_temperature_summary, name="market-temperature-summary"),
]
