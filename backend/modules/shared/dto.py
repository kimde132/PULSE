"""
Shared Data Transfer Objects
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class HoldingDTO:
    stock_id: str
    stock_name: str
    quantity: int


@dataclass(frozen=True)
class RiskItemDTO:
    stock_id: str
    stock_name: str
    quantity: int
    portfolio_weight_pct: float
    stock_temperature: int
    bearish_prob: float
    neutral_prob: float
    bullish_prob: float
    vs_market_gap: int
    signal: str
    reasons: List[str]
    risk_score: float

