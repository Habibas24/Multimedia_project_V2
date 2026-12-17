
import pytest
from fastapi.testclient import TestClient

from backend.main import app
import database.db as db


@pytest.fixture
def client(tmp_path, monkeypatch):
    # Use a separate temporary database for testing
    test_db = tmp_path / "test_nutritrack.db"
    monkeypatch.setattr(db, "DB_PATH", str(test_db))

    with TestClient(app) as test_client:
        yield test_client


def create_test_user(client):
    response = client.post(
        "/profile",
        json={
            "name": "Test User",
            "weight_kg": 70,
            "height_cm": 168,
            "age": 20,
            "gender": "female",
            "activity_level": "moderate",
            "goal": "lose"
        }
    )

    assert response.status_code == 200
    return response.json()["user_id"]


def test_create_profile(client):
    response = client.post(
        "/profile",
        json={
            "name": "Test User",
            "weight_kg": 70,
            "height_cm": 168,
            "age": 20,
            "gender": "female",
            "activity_level": "moderate",
            "goal": "lose"
        }
    )

    assert response.status_code == 200
    data = response.json()

    assert data["success"] is True
    assert "user_id" in data
    assert data["daily_calories"]["daily_goal"] > 0


def test_meal_preview(client):
    response = client.post(
        "/meals/preview",
        json={
            "foods": [
                {"name": "boiled egg", "quantity_g": 100},
                {"name": "banana", "quantity_g": 120}
            ]
        }
    )

    assert response.status_code == 200
    data = response.json()

    assert data["success"] is True
    assert len(data["items"]) == 2
    assert data["total"]["calories"] == pytest.approx(261.8)

    
def test_save_meal(client):
    user_id = create_test_user(client)

    response = client.post(
        "/meals",
        json={
            "user_id": user_id,
            "meal_type": "breakfast",
            "foods": [
                {"name": "boiled egg", "quantity_g": 100},
                {"name": "banana", "quantity_g": 120}
            ]
        }
    )

    assert response.status_code == 200
    data = response.json()

    assert data["success"] is True
    assert data["user_id"] == user_id
    assert "meal_id" in data


def test_daily_summary(client):
    user_id = create_test_user(client)

    client.post(
        "/meals",
        json={
            "user_id": user_id,
            "meal_type": "breakfast",
            "foods": [
                {"name": "boiled egg", "quantity_g": 100},
                {"name": "banana", "quantity_g": 120}
            ]
        }
    )

    response = client.get(
        f"/meals/{user_id}/daily-summary"
    )

    assert response.status_code == 200
    summary = response.json()["summary"]

    assert summary["calories"] == pytest.approx(261.8)
    assert summary["meals_count"] == 1


def test_meal_history(client):
    user_id = create_test_user(client)

    client.post(
        "/meals",
        json={
            "user_id": user_id,
            "meal_type": "breakfast",
            "foods": [
                {"name": "boiled egg", "quantity_g": 100}
            ]
        }
    )

    response = client.get(
        f"/meals/{user_id}/history"
    )

    assert response.status_code == 200
    meals = response.json()["meals"]

    assert len(meals) == 1
    assert meals[0]["meal_type"] == "breakfast"


def test_unknown_food(client):
    response = client.post(
        "/meals/preview",
        json={
            "foods": [
                {"name": "unknown food xyz", "quantity_g": 100}
            ]
        }
    )

    assert response.status_code == 404


def test_invalid_quantity(client):
    response = client.post(
        "/meals/preview",
        json={
            "foods": [
                {"name": "banana", "quantity_g": 0}
            ]
        }
    )

    assert response.status_code == 422


def test_empty_meal(client):
    response = client.post(
        "/meals/preview",
        json={"foods": []}
    )

    assert response.status_code == 400
