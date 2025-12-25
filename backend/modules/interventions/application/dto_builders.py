"""
DTO builders (Application layer utilities for converting domain objects to API responses)
"""

from __future__ import annotations

from typing import Any, Dict
from modules.shared.dto import RiskItemDTO
from modules.sentiment.infra.models import DailyMarketTemperature


def risk_item_to_dict(x: RiskItemDTO) -> Dict[str, Any]:
    """
    RiskItemDTO를 API 응답용 딕셔너리로 변환
    """
    return {
        "stock_id": x.stock_id,
        "stock_name": x.stock_name,
        "quantity": x.quantity,
        "portfolio_weight_pct": x.portfolio_weight_pct,
        "stock_temperature": x.stock_temperature,
        "bearish_prob": x.bearish_prob,
        "vs_market_gap": x.vs_market_gap,
        "signal": x.signal,
        "reasons": x.reasons,
        "risk_score": x.risk_score,
    }


def build_market_payload(market_obj: DailyMarketTemperature, delta_pct: float) -> Dict[str, Any]:
    """
    DailyMarketTemperature를 API 응답용 딕셔너리로 변환
    """
    return {
        "market_temperature": int(market_obj.market_temperature),
        "delta_pct": float(delta_pct),
        "counts": {
            "positive": int(getattr(market_obj, "positive_count", 0) or 0),
            "neutral": int(getattr(market_obj, "neutral_count", 0) or 0),
            "negative": int(getattr(market_obj, "negative_count", 0) or 0),
        },
    }

