from .temperature_calculator import probas_to_temperature
from ..infra.predictor import predict_proba


def infer_market_temperature(text: str) -> dict:
    probas = predict_proba(text)
    temperature = probas_to_temperature(probas)

    return {
        "probas": probas,
        "market_temperature": temperature,
    }
