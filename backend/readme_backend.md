# NutriTrack AI – Backend Integration Guide

## 1. Project Overview

NutriTrack AI is a nutrition tracking website that helps users record their meals and monitor their daily calorie and macronutrient intake.

The backend is built with **FastAPI**, uses **SQLite** for data storage, and provides AI-assisted food recognition and nutrition analysis.

### Main Features
- User profile creation and daily calorie goal calculation.
- Food recognition from images.
- Food extraction from text.
- Speech-to-text processing from audio.
- Nutrition calculation using a food database.
- Meal preview before saving.
- Meal history and daily nutrition summary.

---

## 2. Backend Setup

### Requirements
- Python
- FastAPI
- Uvicorn
- SQLite

### Run the Backend

Open a terminal in the project directory and run:

```bash
pip install -r requirements.txt
```

Then start the server:

```bash
uvicorn backend.main:app --reload
```

The backend will run at:

```text
http://127.0.0.1:8000
```

### API Documentation

Open Swagger UI:

```text
http://127.0.0.1:8000/docs
```

Swagger contains all registered endpoints, request schemas, and response examples.

**Important:** The frontend should use the backend URL as its API base URL, not the Swagger URL.

---

## 3. Main User Flow

The frontend should follow this sequence:

### Step 1: Create User Profile

The user enters:
- Name
- Age
- Gender
- Height
- Weight
- Activity Level
- Goal

The frontend sends the data to:

`POST /profile`

Example request:

```json
{
  "name": "Test User",
  "weight_kg": 70,
  "height_cm": 168,
  "age": 20,
  "gender": "female",
  "activity_level": "moderate",
  "goal": "lose"
}
```

Example response:

```json
{
  "success": true,
  "user_id": 1,
  "profile": {
    "name": "Test User",
    "weight_kg": 70,
    "height_cm": 168,
    "age": 20,
    "gender": "female",
    "activity_level": "moderate",
    "goal": "lose"
  },
  "daily_calories": {
    "bmr": 1489,
    "tdee": 2308,
    "daily_goal": 1808
  }
}
```

**Frontend responsibility:**

Save the returned `user_id` and use it in all subsequent user-related requests.

Display the daily calorie goal on the dashboard.

---

### Step 2: Dashboard

After profile creation, the frontend can display:
- Daily Calorie Goal
- Consumed Calories
- Remaining Calories
- Protein
- Carbohydrates
- Fat
- Number of Meals
- Meal History

Use the Daily Summary endpoint described in Section 6.

---

### Step 3: Add a Meal

The user chooses exactly ONE input method for each meal:

1. Photo
2. Audio
3. Text

The selected input is sent to its corresponding AI processing endpoint.

The backend processes the input and returns detected food items.

**Important:** The frontend should allow the user to review and correct the detected food names.

The final quantity must be entered or confirmed by the user.

---

### Step 4: Enter Food Quantities

After food recognition or extraction, display each detected food item and ask the user to enter its quantity in grams.

Example:

| Food | Quantity |
|---|---:|
| Boiled Egg | 100 g |
| Banana | 120 g |

The frontend must send the selected food names and quantities to the Nutrition Preview endpoint.

**Important:** Quantities extracted from audio or text are not automatically treated as final values. The user confirms the quantities.

---

### Step 5: Nutrition Preview

Endpoint:

`POST /meals/preview`

Request:

```json
{
  "foods": [
    {
      "name": "boiled egg",
      "quantity_g": 100
    },
    {
      "name": "banana",
      "quantity_g": 120
    }
  ]
}
```

Example response:

```json
{
  "success": true,
  "items": [
    {
      "name": "boiled egg",
      "quantity_g": 100,
      "calories": 155,
      "protein": 12.6,
      "carbs": 1.1,
      "fat": 10.6
    },
    {
      "name": "banana",
      "quantity_g": 120,
      "calories": 106.8,
      "protein": 1.3,
      "carbs": 27.4,
      "fat": 0.4
    }
  ],
  "total": {
    "calories": 261.8,
    "protein": 13.9,
    "carbs": 28.5,
    "fat": 11
  }
}
```

**Frontend responsibility:**

Display:
- Each food item.
- Its quantity.
- Its calories and macros.
- Total meal calories.
- Total protein, carbs, and fat.

Allow the user to go back and edit the food list or quantities.

**Important:** This endpoint only calculates nutrition. It does NOT save the meal.

---

### Step 6: Confirm and Save Meal

Only call this endpoint after the user presses the final confirmation button.

Endpoint:

`POST /meals`

Request:

```json
{
  "user_id": 1,
  "meal_type": "breakfast",
  "foods": [
    {
      "name": "boiled egg",
      "quantity_g": 100
    },
    {
      "name": "banana",
      "quantity_g": 120
    }
  ]
}
```

Supported meal types should follow the backend/database conventions. The current example uses `breakfast`.

Example response:

```json
{
  "success": true,
  "message": "Meal saved successfully",
  "meal_id": 1,
  "user_id": 1
}
```

**Frontend responsibility:**
- Show a success message after a successful response.
- Do not show the meal as saved before receiving success.
- Refresh the dashboard after saving.
- Keep the returned `meal_id` if the UI needs to reference the saved meal.

---

## 4. AI Input Endpoints

The user can choose one input method per meal.

### A. Text Input

The user enters a sentence describing their food.

Example:

```text
For breakfast, I ate two boiled eggs and one banana.
```

The backend provides a text analysis endpoint:

`POST /analyze-text`

Use the request schema displayed in Swagger.

The response contains extracted food items.

### B. Audio Input

The user records or uploads an English audio file.

The backend uses:
- Faster-Whisper for speech recognition.
- NLP food extraction to identify food items.

The audio endpoint accepts an uploaded file.

Use the exact multipart/form-data field name and request format shown in Swagger.

### C. Image Input

The user uploads a food image.

The backend uses a pretrained food recognition model to predict the food category.

The response includes the predicted food, confidence, and alternative predictions when available.

Use the exact upload field name and request format shown in Swagger.

**Important for all three methods:**

The AI processing endpoints identify or extract food items. They do not replace the user's final food and quantity review.

Check the live Swagger documentation for the exact audio and image routes and their request schemas before connecting them.

---

## 5. Nutrition Endpoint

The backend also provides a standalone nutrition calculation endpoint:

`POST /nutrition`

It accepts a food name and quantity in grams.

Use this endpoint when a separate nutrition lookup is needed.

For the complete meal workflow, prefer:

`POST /meals/preview`

because it calculates multiple foods and returns the meal totals together.

---

## 6. Dashboard APIs

### A. Daily Summary

Endpoint:

`GET /meals/{user_id}/daily-summary`

Example:

```text
GET /meals/1/daily-summary
```

Example response:

```json
{
  "success": true,
  "summary": {
    "date": "2026-12-17",
    "calories": 261.8,
    "protein": 13.9,
    "carbs": 28.5,
    "fat": 11,
    "meals_count": 1,
    "calorie_goal": 1808,
    "remaining_calories": 1546.2
  }
}
```

Use these values to update the dashboard:

| Backend Field | Frontend Display |
|---|---|
| calories | Consumed Calories |
| calorie_goal | Daily Goal |
| remaining_calories | Remaining Calories |
| protein | Protein |
| carbs | Carbs |
| fat | Fat |
| meals_count | Meals Count |
| date | Selected Date |

The remaining calories are calculated as:

```text
Remaining Calories = Daily Goal - Consumed Calories
```

The remaining value can become negative if the user exceeds their daily goal.

### B. Meal History

Endpoint:

`GET /meals/{user_id}/history`

Example:

```text
GET /meals/1/history
```

Example response:

```json
{
  "success": true,
  "meals": [
    {
      "meal_id": 1,
      "meal_type": "breakfast",
      "created_at": "2026-12-17 00:52:00",
      "items": [
        {
          "name": "boiled egg",
          "quantity_g": 100,
          "calories": 155,
          "protein": 12.6,
          "carbs": 1.1,
          "fat": 10.6
        }
      ],
      "total_calories": 155
    }
  ]
}
```

Use this endpoint to display the user's previous meals.

Each meal contains:
- Meal ID
- Meal type
- Creation date and time
- Food items
- Quantity of each item
- Nutrition values
- Total calories

---

## 7. API Endpoints Summary

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/profile` | Create user profile |
| POST | `/meals/preview` | Calculate meal nutrition without saving |
| POST | `/meals` | Save confirmed meal |
| GET | `/meals/{user_id}/daily-summary` | Get daily nutrition totals |
| GET | `/meals/{user_id}/history` | Get meal history |
| POST | `/analyze-text` | Extract food from text |
| POST | `/nutrition` | Calculate nutrition for a food |
| GET | `/health` | Check backend health |

Audio and image endpoint paths and request schemas should be taken from the live Swagger documentation.

---

## 8. Error Handling

The frontend should handle backend errors properly.

| HTTP Status | Meaning | Suggested UI Behavior |
|---|---|---|
| 200 | Request successful | Display the result |
| 400 | Invalid request or empty meal | Show a validation message |
| 404 | User or food not found | Ask the user to check the selection |
| 422 | Invalid input format or quantity | Highlight the incorrect field |
| 500 | Internal server error | Show a general error message |

### Important Validation Rules

- Food quantity must be greater than zero.
- Food names must exist in the supported food database.
- A meal cannot be empty.
- A valid user ID is required to save a meal.
- The user must confirm before the frontend calls the save endpoint.

Never treat a failed API response as a successful operation.

---

## 9. Important Frontend Integration Rules

1. Store the `user_id` returned by `/profile`.
2. Use the same `user_id` for all meal-related requests.
3. Use one input method per meal: Photo, Audio, or Text.
4. Always let the user review detected food items.
5. Ask the user to confirm the quantity in grams.
6. Call `/meals/preview` before saving.
7. Display the nutrition summary before final confirmation.
8. Call `POST /meals` only after the user confirms.
9. Refresh Daily Summary and Meal History after saving.
10. Do not calculate nutrition independently in the frontend. Use backend results as the source of truth.

### Recommended Frontend Flow

```text
Create Profile
      |
      v
Save user_id
      |
      v
Dashboard
      |
      v
Choose Input Method
      |
      v
Photo / Audio / Text
      |
      v
AI Food Processing
      |
      v
Review Food Items
      |
      v
Enter Quantities (grams)
      |
      v
POST /meals/preview
      |
      v
Display Nutrition Summary
      |
      v
User Confirms
      |
      v
POST /meals
      |
      v
Refresh Dashboard
      |
      v
Update Meal History
```

---

## 10. Backend Testing Status

The backend API has been tested using Pytest and FastAPI TestClient.

Latest test results:

```text
8 passed, 0 failed
```

Tested features:
- Profile creation.
- Nutrition preview.
- Meal saving.
- Daily summary.
- Meal history.
- Unknown food validation.
- Invalid quantity validation.
- Empty meal validation.

The tests use a separate temporary SQLite database.

---

## 11. Notes for the Frontend Developer

- The backend is the source of truth for nutrition calculations.
- The preview endpoint does not save data.
- The save endpoint creates the permanent meal record.
- The returned `user_id` must be preserved between pages.
- Food recognition predictions should be editable by the user.
- Quantity is entered or confirmed by the user in grams.
- Use Swagger to verify exact request schemas, especially for audio and image uploads.
- During local development, both frontend and backend must be running.
- Configure the backend base URL in one place so it can be changed easily.

**Backend API Base URL:**

```text
http://127.0.0.1:8000
```

**Swagger Documentation:**

```text
http://127.0.0.1:8000/docs
```

**The main integration principle:**

AI detects the food → User reviews and enters quantities → Backend calculates nutrition → User confirms → Backend saves the meal → Dashboard updates.