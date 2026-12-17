
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Literal

from services.calorie_calculator import calculate_daily_calories
from database.meal_service import create_user

router = APIRouter()


class ProfileRequest(BaseModel):
    name: str = Field(min_length=1)
    weight_kg: float = Field(gt=0)
    height_cm: float = Field(gt=0)
    age: int = Field(gt=0)
    gender: Literal["male", "female"]
    activity_level: Literal[
        "sedentary", "light", "moderate", "active", "very_active"
    ]
    goal: Literal["lose", "maintain", "gain"]


@router.post("/profile")
def create_profile(request: ProfileRequest):
    try:
        # Step 1: Calculate daily calories
        result = calculate_daily_calories(
            weight_kg=request.weight_kg,
            height_cm=request.height_cm,
            age=request.age,
            gender=request.gender,
            activity_level=request.activity_level,
            goal=request.goal
        )

        # Step 2: Save user in SQLite
        user_id = create_user(
            name=request.name,
            age=request.age,
            gender=request.gender,
            height_cm=request.height_cm,
            weight_kg=request.weight_kg,
            goal=request.goal,
            activity_level=request.activity_level,
            daily_calorie_goal=result["daily_goal"]
        )

        # Step 3: Return user ID and calorie results
        return {
            "success": True,
            "user_id": user_id,
            "profile": request.model_dump(),
            "daily_calories": result
        }

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Profile creation failed: {str(error)}"
        )
