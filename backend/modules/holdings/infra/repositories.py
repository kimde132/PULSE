"""
Holdings repositories (ORM access)
"""

from __future__ import annotations

from typing import List
from modules.shared.dto import HoldingDTO
from modules.holdings.infra.models import Portfolio
from modules.assets.infra.models import Stock


def load_user_holdings(user) -> List[HoldingDTO]:
    """
    사용자의 모든 보유 종목을 DTO 리스트로 반환
    """
    portfolio_items = (
        Portfolio.objects
        .filter(user=user)
        .select_related('stock')
        .all()
    )

    holdings: List[HoldingDTO] = []
    for item in portfolio_items:
        stock = item.stock
        holdings.append(
            HoldingDTO(
                stock_id=stock.stock_id,
                stock_name=stock.stock_name,
                quantity=item.quantity,
            )
        )

    return holdings
