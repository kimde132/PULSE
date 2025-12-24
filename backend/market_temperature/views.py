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


def _parse_date_or_400(date_str: str) -> date | None:
    """
    YYYY-MM-DD 파싱 실패 시 None 반환 (view에서 400 처리)
    """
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
        target_date = _parse_date_or_400(date_str)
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
