"""تحميل الموديل وتشغيل Prediction."""
import os
os.environ["KERAS_BACKEND"] = "tensorflow"

import json
from pathlib import Path

import numpy as np
import keras

MODEL_ID = "hf://sirunchained/Food-101-image-classifier"
LABELS_PATH = Path(__file__).parent / "labels.json"
IMAGE_SIZE = 256

_model = None
_labels = None


def get_labels():
    global _labels
    if _labels is None:
        with open(LABELS_PATH, "r", encoding="utf-8") as f:
            _labels = json.load(f)
    return _labels


def get_model():
    """بيحمل الموديل مرة واحدة بس (أول مرة بينزله من Hugging Face)."""
    global _model
    if _model is None:
        _model = keras.saving.load_model(MODEL_ID)
    return _model


def predict_from_array(img_array, top_k=3):
    """
    img_array: numpy array شكله (1, 256, 256, 3) و dtype float32
    بيرجع لستة فيها أعلى top_k توقعات.
    """
    model = get_model()
    labels = get_labels()

    preds = model.predict(img_array, verbose=0)[0].astype("float32")
    top_idx = np.argsort(preds)[::-1][:top_k]

    return [
        {"name": labels[i].replace("_", " "), "confidence": round(float(preds[i]), 4)}
        for i in top_idx
    ]