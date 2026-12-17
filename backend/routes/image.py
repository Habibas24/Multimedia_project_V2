
from fastapi import APIRouter, UploadFile, File, HTTPException
from pathlib import Path
import shutil
import uuid

from ai.image.image_service import predict_food

router = APIRouter()

UPLOAD_DIR = Path("uploads/images")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


@router.post("/analyze-image")
async def analyze_image(file: UploadFile = File(...)):

    file_extension = Path(file.filename).suffix.lower()

    if file_extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported image format"
        )

    image_path = UPLOAD_DIR / f"{uuid.uuid4()}{file_extension}"

    try:
        with image_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        result = predict_food(str(image_path))

        return {
            "food": result["name"],
            "confidence": result["confidence"],
            "alternatives": result["alternatives"],
            "message": "Please review the detected food before confirming."
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Image processing failed: {str(error)}"
        )

    finally:
        if image_path.exists():
            image_path.unlink()
