"""
Risk calculation domain logic
Pure business logic for calculating risk scores and selecting top risk items.
No HTTP/ORM/External API dependencies.
"""

from __future__ import annotations

from typing import List, Tuple
from modules.shared.dto import HoldingDTO, RiskItemDTO
from modules.shared.utils import clamp01


def calculate_risk_score(
    weight_pct: float,
    stock_temp: int,
    market_temp: int,
    bearish_prob: float,
) -> float:
    """
    위험 점수 계산 (순수 도메인 로직)
    
    Args:
        weight_pct: 포트폴리오 내 비중 (%)
        stock_temp: 종목 온도
        market_temp: 시장 온도
        bearish_prob: 부정 확률
    
    Returns:
        위험 점수 (0.0 ~ 1.0)
    """
    w = weight_pct / 100.0
    gap = max(0.0, (stock_temp - market_temp) / 100.0)  # 시장 대비 과열만 위험 가중
    bear = bearish_prob
    risk_score = clamp01(w * 0.55 + gap * 0.30 + bear * 0.15)
    return risk_score


def classify_signal(stock_temp: int, vs_gap: int, weight_pct: float, bearish_prob: float) -> str:
    """
    신호 분류 (정책)
    
    우선순위: overheated > concentrated > bearish > watch
    """
    if stock_temp >= 70 and vs_gap >= 10:
        return "overheated"
    if weight_pct >= 30.0:
        return "concentrated"
    if bearish_prob >= 0.45:
        return "bearish"
    return "watch"


def build_reasons(
    market_temperature: int,
    stock_temperature: int,
    vs_market_gap: int,
    bearish_prob: float,
    weight_pct: float,
    signal: str,
) -> List[str]:
    """
    이유 생성 (정책)
    """
    reasons: List[str] = []

    if vs_market_gap >= 10:
        reasons.append(f"시장 온도 대비 과열 구간(+{vs_market_gap})")
    elif vs_market_gap > 0:
        reasons.append(f"시장 온도 대비 다소 높은 편(+{vs_market_gap})")

    if bearish_prob >= 0.45:
        reasons.append(f"부정 확률이 높음({bearish_prob:.2f})")
    elif bearish_prob >= 0.30:
        reasons.append(f"부정 확률이 상대적으로 높음({bearish_prob:.2f})")

    if weight_pct >= 30.0:
        reasons.append(f"보유 비중이 높아 변동성 노출이 큼({weight_pct:.1f}%)")
    elif weight_pct >= 20.0:
        reasons.append(f"보유 비중이 큰 편({weight_pct:.1f}%)")

    # 최소 2개는 채우기
    if len(reasons) < 2:
        reasons.append("단기 변동성에 대비한 리스크 점검 필요")

    return reasons


def build_risk_items(
    holdings: List[HoldingDTO],
    market_temperature: int,
    daily_map: dict,  # stock_id -> StockDailyMarketTemperature
) -> Tuple[List[RiskItemDTO], List[str]]:
    """
    위험 아이템 리스트 생성 및 TOP N 선정 전 단계
    
    Returns:
        (risk_items, missing_stock_ids)
    """
    total_qty = sum(h.quantity for h in holdings) or 1

    risk_items: List[RiskItemDTO] = []
    missing: List[str] = []

    for h in holdings:
        daily = daily_map.get(h.stock_id)
        if not daily:
            missing.append(h.stock_id)
            continue  # 정책: 데이터 없는 종목은 ranking에서 제외

        stock_temp = int(getattr(daily, "market_temperature", 0) or 0)
        bearish_prob = float(getattr(daily, "bearish_prob", 0.0) or 0.0)
        neutral_prob = float(getattr(daily, "neutral_prob", 0.0) or 0.0)
        bullish_prob = float(getattr(daily, "bullish_prob", 0.0) or 0.0)

        weight_pct = (h.quantity / total_qty) * 100.0
        vs_gap = int(stock_temp - market_temperature)

        # Domain 함수 호출
        risk_score = calculate_risk_score(weight_pct, stock_temp, market_temperature, bearish_prob)
        signal = classify_signal(stock_temp, vs_gap, weight_pct, bearish_prob)
        reasons = build_reasons(market_temperature, stock_temp, vs_gap, bearish_prob, weight_pct, signal)

        risk_items.append(
            RiskItemDTO(
                stock_id=h.stock_id,
                stock_name=h.stock_name,
                quantity=h.quantity,
                portfolio_weight_pct=round(weight_pct, 1),
                stock_temperature=stock_temp,
                bearish_prob=round(bearish_prob, 4),
                neutral_prob=round(neutral_prob, 4),
                bullish_prob=round(bullish_prob, 4),
                vs_market_gap=vs_gap,
                signal=signal,
                reasons=reasons,
                risk_score=round(risk_score, 4),
            )
        )

    return risk_items, missing


def select_top_risk_items(risk_items: List[RiskItemDTO], top_n: int) -> List[RiskItemDTO]:
    """
    위험 점수 기준으로 TOP N 선정
    """
    risk_items_sorted = sorted(risk_items, key=lambda x: x.risk_score, reverse=True)
    return risk_items_sorted[:top_n]

