from __future__ import annotations

from datetime import date

from django.utils import timezone
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from market_temperature.services.temperature_service import (
    get_or_create_daily_market_temperature,
    calc_delta_pct,
)
from market_temperature.services.stock_temperature_service import (
    get_stock_daily_temperature,
    get_stock_temperature_series,
    default_recent_range,
)


def _parse_date_or_none(date_str: str) -> date | None:
    try:
        return date.fromisoformat(date_str)
    except (TypeError, ValueError):
        return None


@api_view(["GET"])
def market_temperature_summary(request):
    """
    GET /api/market/temperature/?date=YYYY-MM-DD
    """
    date_str = request.query_params.get("date")
    if date_str:
        target_date = _parse_date_or_none(date_str)
        if not target_date:
            return Response(
                {"detail": "Invalid date format. Use YYYY-MM-DD."},
                status=status.HTTP_400_BAD_REQUEST,
            )
    else:
        target_date = timezone.localdate()

    daily = get_or_create_daily_market_temperature(target_date)
    delta = calc_delta_pct(target_date, lookback_days=7)

    data = {
        "date": daily.date.isoformat(),
        "market_temperature": int(daily.market_temperature),
        "delta_pct": round(float(delta), 2),
        "counts": {
            "positive": int(daily.positive_count),
            "neutral": int(daily.neutral_count),
            "negative": int(daily.negative_count),
        },
    }
    return Response(data, status=status.HTTP_200_OK)


@api_view(["GET"])
def stock_temperature_daily(request, stock_id: str):
    """
    GET /api/stocks/<stock_id>/temperature/?date=YYYY-MM-DD (optional, default=today)
    """
    date_str = request.query_params.get("date")
    if date_str:
        target_date = _parse_date_or_none(date_str)
        if not target_date:
            return Response(
                {"detail": "Invalid date format. Use YYYY-MM-DD."},
                status=status.HTTP_400_BAD_REQUEST,
            )
    else:
        target_date = timezone.localdate()

    row = get_stock_daily_temperature(stock_id=stock_id, target_date=target_date)
    if not row:
        return Response(
            {"detail": "No data for given stock/date."},
            status=status.HTTP_404_NOT_FOUND,
        )

    data = {
        "stock_id": str(stock_id),
        "date": row.date.isoformat(),
        "market_temperature": int(row.market_temperature),
        "probs": {
            "bearish": float(row.bearish_prob),
            "neutral": float(row.neutral_prob),
            "bullish": float(row.bullish_prob),
        },
        "sample_count": int(row.sample_count),
    }
    return Response(data, status=status.HTTP_200_OK)


@api_view(["GET"])
def stock_temperature_series(request, stock_id: str):
    """
    GET /api/stocks/<stock_id>/temperature/series/?start=YYYY-MM-DD&end=YYYY-MM-DD
    - start/end 둘 다 없으면 최근 30일
    - 하나만 있으면 400
    """
    start_str = request.query_params.get("start")
    end_str = request.query_params.get("end")

    if start_str or end_str:
        if not (start_str and end_str):
            return Response(
                {"detail": "Both start and end are required when using range query."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        start_date = _parse_date_or_none(start_str)
        end_date = _parse_date_or_none(end_str)
        if not start_date or not end_date:
            return Response(
                {"detail": "Invalid date format. Use YYYY-MM-DD."},
                status=status.HTTP_400_BAD_REQUEST,
            )
    else:
        start_date, end_date = default_recent_range(days=30)

    if start_date > end_date:
        
        return Response(
            {"detail": "start must be <= end."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    qs = get_stock_temperature_series(stock_id=stock_id, start_date=start_date, end_date=end_date)

    items = [
        {
            "date": r.date.isoformat(),
            "market_temperature": int(r.market_temperature),
            "sample_count": int(r.sample_count),
        }
        for r in qs
    ]

    data = {
        "stock_id": str(stock_id),
        "start": start_date.isoformat(),
        "end": end_date.isoformat(),
        "items": items,
    }
    return Response(data, status=status.HTTP_200_OK)
