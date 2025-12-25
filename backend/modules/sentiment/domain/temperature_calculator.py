"""
Pure temperature calculation logic (domain layer)
No HTTP/ORM dependencies
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class MarketSummary:
    date: date
    market_temperature: int
    sample_count: int
    positive_count: int
    neutral_count: int
    negative_count: int


def calc_market_summary(stock_daily_temps) -> MarketSummary:
    """
    종목별 일별 온도 리스트에서 시장 요약을 계산한다.
    
    Args:
        stock_daily_temps: StockDailyMarketTemperature 객체들의 iterable
    
    Returns:
        MarketSummary
    """
    weighted_sum = 0
    sample_sum = 0

    positive = 0
    neutral = 0
    negative = 0

    target_date = None
    for r in stock_daily_temps:
        if target_date is None:
            target_date = r.date
        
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
            date=target_date or date.today(),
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
    """
    감정 확률(bearish/neutral/bullish)을 온도(0~100)로 변환한다.
    """
    p_bear = probas["bearish"]
    p_neutral = probas["neutral"]
    p_bull = probas["bullish"]

    # 가중 평균: bear=0, neutral=50, bull=100
    temp = p_bear * 0 + p_neutral * 50 + p_bull * 100

    # 안전장치(0~100)
    temp = max(0, min(100, int(round(temp))))

    return temp
