"""
Sentiment repositories (ORM access and temperature operations)
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import Dict, List

from django.db import transaction
from django.utils import timezone

from modules.sentiment.infra.models import DailyMarketTemperature, StockDailyMarketTemperature
from modules.sentiment.domain.temperature_calculator import calc_market_summary, probas_to_temperature
from modules.sentiment.infra.predictor import predict_proba


def infer_market_temperature(text: str) -> dict:
    """
    텍스트로부터 시장 온도 추론 (ML 모델 사용)
    """
    probas = predict_proba(text)
    temperature = probas_to_temperature(probas)

    return {
        "probas": probas,
        "market_temperature": temperature,
    }


@transaction.atomic
def upsert_daily_market_temperature(target_date: date):
    """
    target_date의 StockDailyMarketTemperature를 집계하여 DailyMarketTemperature를 생성/업데이트한다.
    """
    qs = StockDailyMarketTemperature.objects.filter(date=target_date)
    if not qs.exists():
        # 데이터가 없으면 기본값으로 생성
        DailyMarketTemperature.objects.update_or_create(
            date=target_date,
            defaults={
                "market_temperature": 50,
                "sample_count": 0,
                "positive_count": 0,
                "neutral_count": 0,
                "negative_count": 0,
            },
        )
        return

    # 집계 계산
    summary = calc_market_summary(qs)
    
    DailyMarketTemperature.objects.update_or_create(
        date=target_date,
        defaults={
            "market_temperature": summary.market_temperature,
            "sample_count": summary.sample_count,
            "positive_count": summary.positive_count,
            "neutral_count": summary.neutral_count,
            "negative_count": summary.negative_count,
        },
    )


def get_or_create_daily_market_temperature(target_date: date) -> DailyMarketTemperature:
    """
    DailyMarketTemperature를 조회하거나 생성한다.
    없으면 오늘의 StockDailyMarketTemperature 집계로 생성한다.
    """
    obj, _ = DailyMarketTemperature.objects.get_or_create(
        date=target_date,
        defaults={
            "market_temperature": 50,
            "sample_count": 0,
            "positive_count": 0,
            "neutral_count": 0,
            "negative_count": 0,
        },
    )
    return obj


def calc_delta_pct(target_date: date, lookback_days: int = 7) -> float:
    """
    target_date의 온도를 기준으로 lookback_days 전 평균 대비 변화율(%) 계산
    """
    target_obj = get_or_create_daily_market_temperature(target_date)
    today_value = float(target_obj.market_temperature)

    # lookback_days 전부터 target_date 전날까지의 평균
    base_start = target_date - timedelta(days=lookback_days)
    base_end = target_date - timedelta(days=1)

    base_objs = DailyMarketTemperature.objects.filter(
        date__gte=base_start,
        date__lte=base_end,
    )

    if not base_objs.exists():
        return 0.0

    base_avg = sum(float(o.market_temperature) for o in base_objs) / base_objs.count()

    if base_avg == 0.0:
        return 0.0

    return (today_value - base_avg) / base_avg * 100.0


def get_stock_daily_temperature(stock_id: str, target_date: date):
    """
    종목의 특정 날짜 온도를 조회한다.
    """
    return (
        StockDailyMarketTemperature.objects
        .select_related("stock")
        .filter(stock__stock_id=stock_id, date=target_date)
        .first()
    )


def get_stock_temperature_series(stock_id: str, start_date: date, end_date: date):
    """
    종목의 온도 시리즈를 조회한다.
    """
    return (
        StockDailyMarketTemperature.objects
        .filter(
            stock__stock_id=stock_id,
            date__gte=start_date,
            date__lte=end_date
        )
        .order_by("date")
        .only("date", "market_temperature", "sample_count")
    )


def default_recent_range(days: int = 30) -> tuple[date, date]:
    """최근 N일 범위 반환"""
    end_date = timezone.localdate()
    start_date = end_date - timedelta(days=days - 1)
    return start_date, end_date


def load_stock_daily_temperature_map(target_date: date, stock_ids: List[str]) -> Dict[str, any]:
    """
    종목별 일별 온도를 딕셔너리로 조회 (stock_id -> StockDailyMarketTemperature)
    """
    qs = (
        StockDailyMarketTemperature.objects
        .filter(date=target_date, stock__stock_id__in=stock_ids)
        .select_related("stock")
    )

    m: Dict[str, StockDailyMarketTemperature] = {}
    for row in qs:
        stock = getattr(row, "stock", None)
        if not stock:
            continue
        sid = getattr(stock, "stock_id", None) or getattr(stock, "code", None) or str(getattr(stock, "id", ""))
        m[str(sid)] = row
    return m
