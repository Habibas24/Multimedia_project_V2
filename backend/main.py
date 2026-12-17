
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.routes import audio
from backend.routes import image
from backend.routes import audio, image, nutrition
from backend.routes import audio, image, nutrition, text
from backend.routes import audio, image, nutrition, text, profile
from database.db import init_db
from backend.routes import meals

app = FastAPI(
    title="NutriTrack AI API",
    description="API for food recognition and nutrition tracking",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(audio.router)
app.include_router(image.router)
app.include_router(nutrition.router)
app.include_router(text.router)
app.include_router(profile.router)
app.include_router(meals.router)


@app.get("/")
def home():
    return {
        "message": "Welcome to NutriTrack AI API",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.on_event("startup")
def startup():
    init_db()

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)