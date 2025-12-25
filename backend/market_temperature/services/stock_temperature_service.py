from __future__ import annotations

from datetime import date, timedelta

from django.utils import timezone

from stocks.models import StockDailyMarketTemperature


def get_stock_daily_temperature(stock_id: str, target_date: date) -> StockDailyMarketTemperature | None:
    return (
        StockDailyMarketTemperature.objects
        .select_related("stock")
        .filter(stock_id=stock_id, date=target_date)
        .first()
    )


def get_stock_temperature_series(stock_id: str, start_date: date, end_date: date):
    return (
        StockDailyMarketTemperature.objects
        .filter(stock_id=stock_id, date__gte=start_date, date__lte=end_date)
        .order_by("date")
        .only("date", "market_temperature", "sample_count")
    )


def default_recent_range(days: int = 30) -> tuple[date, date]:
    end = timezone.localdate()
    start = end - timedelta(days=days - 1)
    return start, end
