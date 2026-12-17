
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List

from services.nutrition_service import get_food_nutrition

router = APIRouter()


class FoodItem(BaseModel):
    name: str
    quantity_g: float = Field(gt=0)


class MealPreviewRequest(BaseModel):
    foods: List[FoodItem]


@router.post("/meals/preview")
def preview_meal(request: MealPreviewRequest):
    if not request.foods:
        raise HTTPException(status_code=400, detail="Meal cannot be empty")

    results = []
    total = {
        "calories": 0,
        "protein": 0,
        "carbs": 0,
        "fat": 0
    }

    for item in request.foods:
        nutrition = get_food_nutrition(
            item.name,
            item.quantity_g
        )

        if nutrition is None:
            raise HTTPException(
                status_code=404,
                detail=f"Food not found: {item.name}"
            )

        results.append({
            "name": item.name,
            "quantity_g": item.quantity_g,
            **nutrition
        })

        for key in total:
            total[key] += nutrition[key]

    return {
        "success": True,
        "items": results,
        "total": {
            key: round(value, 2)
            for key, value in total.items()
        }
    }


from database.meal_service import save_meal, get_user


class SaveMealRequest(BaseModel):
    user_id: int = Field(gt=0)
    foods: List[FoodItem]
    meal_type: str = "other"


@router.post("/meals")
def confirm_and_save_meal(request: SaveMealRequest):

    user = get_user(request.user_id)

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    if not request.foods:
        raise HTTPException(
            status_code=400,
            detail="Meal cannot be empty"
        )

    foods_to_save = []

    for item in request.foods:
        nutrition = get_food_nutrition(
            item.name,
            item.quantity_g
        )

        if nutrition is None:
            raise HTTPException(
                status_code=404,
                detail=f"Food not found: {item.name}"
            )

        foods_to_save.append({
            "name": item.name,
            "quantity_g": item.quantity_g,
            **nutrition
        })

    meal_id = save_meal(
        user_id=request.user_id,
        foods=foods_to_save,
        meal_type=request.meal_type
    )

    return {
        "success": True,
        "message": "Meal saved successfully",
        "meal_id": meal_id,
        "user_id": request.user_id
    }


from database.meal_service import get_daily_summary, get_meal_history


@router.get("/meals/{user_id}/daily-summary")
def daily_summary(user_id: int):

    user = get_user(user_id)

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return {
        "success": True,
        "summary": get_daily_summary(user_id)
    }


@router.get("/meals/{user_id}/history")
def meal_history(user_id: int):

    user = get_user(user_id)

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return {
        "success": True,
        "meals": get_meal_history(user_id)
    }

