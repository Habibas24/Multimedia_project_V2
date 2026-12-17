
"""تحميل الموديل وتشغيل Prediction."""

import os
os.environ["KERAS_BACKEND"] = "tensorflow"

import json
from pathlib import Path

import numpy as np
import keras
from huggingface_hub import hf_hub_download

MODEL_REPO = "sirunchained/Food-101-image-classifier"
MODEL_FILENAME = "effnetB0_food_model.keras"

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
    global _model

    if _model is None:
        model_path = hf_hub_download(
            repo_id=MODEL_REPO,
            filename=MODEL_FILENAME
        )

        _model = keras.saving.load_model(
            model_path,
            compile=False
        )

    return _model


def predict_from_array(img_array, top_k=3):
    """
    img_array: numpy array (1, 256, 256, 3)
    """
    model = get_model()
    labels = get_labels()

    preds = model.predict(img_array, verbose=0)[0].astype("float32")
    top_idx = np.argsort(preds)[::-1][:top_k]

    return [
        {
            "name": labels[i].replace("_", " "),
            "confidence": round(float(preds[i]), 4)
        }
        for i in top_idx
    ]
