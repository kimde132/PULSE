from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from stocks.models import StockDailyMarketTemperature


@dataclass(frozen=True)
class MarketSummary:
    date: date
    market_temperature: int
    sample_count: int
    positive_count: int
    neutral_count: int
    negative_count: int


def calc_market_summary(target_date: date) -> MarketSummary:
    """
    원천(stocks.StockDailyMarketTemperature)에서 target_date의 시장 요약을 계산한다.
    - 가중 평균: sample_count
    - 분포(counts): 종목 수 기준 (가중치 X)
    """
    rows = (
        StockDailyMarketTemperature.objects.filter(date=target_date)
        .only("market_temperature", "sample_count")
        .iterator()
    )

    weighted_sum = 0
    sample_sum = 0

    positive = 0
    neutral = 0
    negative = 0

    for r in rows:
        temp = int(r.market_temperature)
        sc = int(r.sample_count)

        # weighted average
        weighted_sum += temp * sc
        sample_sum += sc

        # counts by stock temperature (no weight)
        if temp >= 56:
            positive += 1
        elif 45 <= temp <= 55:
            neutral += 1
        else:
            negative += 1

    if sample_sum <= 0:
        return MarketSummary(
            date=target_date,
            market_temperature=50,
            sample_count=0,
            positive_count=0,
            neutral_count=0,
            negative_count=0,
        )

    market_temp = round(weighted_sum / sample_sum)

    # 안전장치(0~100)
    market_temp = max(0, min(100, int(market_temp)))

    return MarketSummary(
        date=target_date,
        market_temperature=market_temp,
        sample_count=sample_sum,
        positive_count=positive,
        neutral_count=neutral,
        negative_count=negative,
    )


def probas_to_temperature(probas: dict) -> int:
    p_bear = probas["bearish"]
    p_neu = probas["neutral"]
    p_bull = probas["bullish"]

    direction = (p_bull - p_bear) * (1 - p_neu)
    temperature = 50 + direction * 50

    return max(0, min(100, round(temperature)))
