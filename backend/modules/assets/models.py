"""
Assets module models
Django automatically discovers models by importing this module
"""

from modules.assets.infra.models import (
    Industry,
    Stock,
    StockDaily,
)

__all__ = ['Industry', 'Stock', 'StockDaily']

