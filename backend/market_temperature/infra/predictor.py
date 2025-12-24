import torch
from torch.nn.functional import softmax
from .model_loader import get_model_bundle, LABEL_ORDER


@torch.inference_mode()
def predict_proba(text: str) -> dict:
    if not text.strip():
        return {"bearish": 0.0, "neutral": 1.0, "bullish": 0.0}

    tokenizer, model, device = get_model_bundle()

    inputs = tokenizer(
        text,
        return_tensors="pt",
        truncation=True,
        max_length=256,
    )
    inputs = {k: v.to(device) for k, v in inputs.items()}

    outputs = model(**inputs)
    probs = softmax(outputs.logits, dim=-1)[0].cpu().tolist()

    return {LABEL_ORDER[i]: probs[i] for i in range(3)}
