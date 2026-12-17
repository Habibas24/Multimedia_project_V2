
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from services.nutrition_service import get_food_nutrition

router = APIRouter()


class NutritionRequest(BaseModel):
    food_name: str
    quantity_grams: float = Field(gt=0)


@router.post("/nutrition")
def calculate_nutrition(request: NutritionRequest):

    try:
        result = get_food_nutrition(
            request.food_name,
            request.quantity_grams
        )

        if result is None:
            raise HTTPException(
                status_code=404,
                detail=f"Food '{request.food_name}' not found in database"
            )

        return {
            "success": True,
            "nutrition": result
        }

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Nutrition calculation failed: {str(error)}"
        )
