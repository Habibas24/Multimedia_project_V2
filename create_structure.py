
from pathlib import Path

project_structure = {
    "frontend": [
        "index.html",
        "profile.html",
        "meal.html",
        "dashboard.html",
        "css/style.css",
        "js/api.js",
        "js/profile.js",
        "js/meal.js",
        "js/dashboard.js",
    ],

    "backend": [
        "main.py",
        "requirements.txt",
        "routes/__init__.py",
        "routes/profile.py",
        "routes/image.py",
        "routes/audio.py",
        "routes/nutrition.py",
        "routes/meals.py",
    ],

    "ai": [
        "image/food_recognition.py",
        "image/image_service.py",
        "image/labels.json",
        "audio/speech_recognition.py",
        "audio/food_extraction.py",
        "audio/food_aliases.json",
    ],

    "data": [
        "food_database.csv",
    ],

    "services": [
        "nutrition_service.py",
        "calorie_calculator.py",
    ],

    "database": [
        "db.py",
        "schema.sql",
        "meal_service.py",
    ],

    "uploads": [
        "images/.gitkeep",
        "audio/.gitkeep",
    ],
}

root = Path(".")

# Create folders and files
for folder, files in project_structure.items():
    for file in files:
        file_path = root / folder / file
        file_path.parent.mkdir(parents=True, exist_ok=True)

        if not file_path.exists():
            file_path.touch()

# Root files
root_files = [
    ".env.example",
    ".gitignore",
    "README.md",
]

for file in root_files:
    path = root / file
    if not path.exists():
        path.touch()

# Add default .gitignore content
gitignore = root / ".gitignore"
gitignore.write_text(
    ".env\n"
    "__pycache__/\n"
    "*.py[cod]\n"
    ".venv/\n"
    "venv/\n"
    "*.db\n"
    "uploads/images/*\n"
    "!uploads/images/.gitkeep\n"
    "uploads/audio/*\n"
    "!uploads/audio/.gitkeep\n"
    "data/*.csv\n"
    "!data/.gitkeep\n"
    "models/\n"
    ".DS_Store\n",
    encoding="utf-8"
)

print("NutriTrack-AI structure created successfully!")
