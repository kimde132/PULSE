def probas_to_temperature(probas: dict) -> int:
    p_bear = probas["bearish"]
    p_neu = probas["neutral"]
    p_bull = probas["bullish"]

    direction = (p_bull - p_bear) * (1 - p_neu)
    temperature = 50 + direction * 50

    return max(0, min(100, round(temperature)))
