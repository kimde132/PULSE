from pathlib import Path
from threading import Lock
import torch
from django.conf import settings
from transformers import AutoTokenizer, AutoModelForSequenceClassification

LABEL_ORDER = ('bearish', 'neutral', 'bullish')

_bundle = None
_lock = Lock()


def get_model_bundle():
    global _bundle
    if _bundle:
        return _bundle
    
    with _lock:
        if _bundle:
            return _bundle
        
        device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        model_dir = Path(settings.MARKET_TEMP_MODEL_DIR)
        
        tokenizer = AutoTokenizer.from_pretrained(model_dir, use_fast=True)
        model = AutoModelForSequenceClassification.from_pretrained(model_dir)
        model.to(device)
        model.eval()
        
        _bundle = (tokenizer, model, device)
        return _bundle