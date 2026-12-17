
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from ai.audio.food_extraction import extract_food_items

router = APIRouter()


class TextRequest(BaseModel):
    text: str


@router.post("/analyze-text")
def analyze_text(request: TextRequest):
    try:
        if not request.text.strip():
            raise HTTPException(
                status_code=400,
                detail="Text input cannot be empty"
            )

        food_items = extract_food_items(request.text)

        if not food_items:
            raise HTTPException(
                status_code=400,
                detail="No food items detected"
            )

        return {
            "input_text": request.text,
            "food_items": food_items,
            "message": "Please review the detected food and quantities before confirming."
        }

    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Text processing failed: {str(error)}"
        )
