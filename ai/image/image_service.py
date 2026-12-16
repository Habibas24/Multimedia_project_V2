"""تجهيز الصورة وإرجاع النتيجة بالشكل الموحد للفريق."""
from pathlib import Path

import numpy as np
from PIL import Image

from .food_recognition import predict_from_array, IMAGE_SIZE

ALLOWED_EXT = {".jpg", ".jpeg", ".png", ".webp"}


def preprocess_image(image_path):
    img = Image.open(image_path).convert("RGB")      # يحل مشكلة png / الشفافية
    img = img.resize((IMAGE_SIZE, IMAGE_SIZE))
    arr = np.array(img, dtype="float32")             # من غير قسمة على 255
    return np.expand_dims(arr, axis=0)               # (1, 256, 256, 3)


def predict_food(image_path):
    """
    الـ Function اللي Member 3 هيستدعيها.
    Output:
    {
      "name": "pizza",
      "confidence": 0.94,
      "alternatives": [{"name": "...", "confidence": ...}, ...]
    }
    """
    path = Path(image_path)
    if not path.exists():
        raise FileNotFoundError(f"Image not found: {image_path}")
    if path.suffix.lower() not in ALLOWED_EXT:
        raise ValueError(f"Unsupported image type: {path.suffix}")

    arr = preprocess_image(path)
    results = predict_from_array(arr, top_k=3)

    return {
        "name": results[0]["name"],
        "confidence": results[0]["confidence"],
        "alternatives": results[1:],   # عشان المستخدم يصحح لو التوقع غلط
    }