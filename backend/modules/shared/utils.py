"""
Shared utilities
"""


def clamp01(x: float) -> float:
    """Clamp value between 0.0 and 1.0"""
    return max(0.0, min(1.0, x))

