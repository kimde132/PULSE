"""
Holdings module models
Django automatically discovers models by importing this module
"""

from modules.holdings.infra.models import (
    Portfolio,
)

__all__ = ['Portfolio']

