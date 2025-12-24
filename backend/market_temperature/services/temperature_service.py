from __future__ import annotations

from datetime import date, timedelta

from django.db import transaction
from django.db.models import Avg

from market_temperature.models import DailyMarketTemperature
from market_temperature.services.temperature_calculator import calc_market_summary
from market_temperature.services.temperature_calculator import probas_to_temperature
from market_temperature.infra.predictor import predict_proba


def infer_market_temperature(text: str) -> dict:
    probas = predict_proba(text)
    temperature = probas_to_temperature(probas)

    return {
        "probas": probas,
        "market_temperature": temperature,
    }

@transaction.atomic
def upsert_daily_market_temperature(target_date: date) -> DailyMarketTemperature:
    """
    target_date의 시장 요약을 계산하고 DailyMarketTemperature에 upsert 한다.
    """
    summary = calc_market_summary(target_date)

    obj, _created = DailyMarketTemperature.objects.update_or_create(
        date=summary.date,
        defaults={
            "market_temperature": summary.market_temperature,
            "sample_count": summary.sample_count,
            "positive_count": summary.positive_count,
            "neutral_count": summary.neutral_count,
            "negative_count": summary.negative_count,
        },
    )
    return obj


def get_or_create_daily_market_temperature(target_date: date) -> DailyMarketTemperature:
    """
    캐시가 있으면 가져오고, 없으면 계산 후 생성한다.
    """
    obj = DailyMarketTemperature.objects.filter(date=target_date).first()
    if obj:
        return obj
    return upsert_daily_market_temperature(target_date)


def calc_delta_pct(target_date: date, lookback_days: int = 7) -> float:
    """
    여론 기류 변화율(%) = (오늘 - 최근 7일 평균) / 최근 7일 평균 * 100
    - 최근 7일 평균은 date 기준으로 과거 7일(오늘 제외) 데이터 사용
    - base 데이터 부족(7일 미만) or base_avg=0 이면 0.0
    """
    today_obj = get_or_create_daily_market_temperature(target_date)
    today_value = float(today_obj.market_temperature)

    start_date = target_date - timedelta(days=lookback_days)
    end_date = target_date - timedelta(days=1)

    qs = DailyMarketTemperature.objects.filter(date__gte=start_date, date__lte=end_date)

    # 데이터가 7일치 미만이면 부족으로 간주
    if qs.count() < lookback_days:
        return 0.0

    base_avg = qs.aggregate(avg=Avg("market_temperature"))["avg"]
    if not base_avg:
        return 0.0

    base_avg = float(base_avg)
    if base_avg == 0.0:
        return 0.0

    return (today_value - base_avg) / base_avg * 100.0
