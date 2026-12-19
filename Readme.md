# NutriTrack AI 🍎
### AI-Powered Multimodal Nutrition Tracking System

**Better Food Awareness. Smarter Nutrition Tracking.**

NutriTrack AI is a web-based nutrition tracking application that combines Artificial Intelligence and Multimedia technologies to make meal logging easier and more accessible.

Users can record their meals using **food images, English audio recordings, or text descriptions**. The system processes each input using appropriate AI and NLP techniques, identifies food items, and calculates their nutritional values after the user reviews the results and confirms the quantities.

The application brings Computer Vision, Speech Recognition, Natural Language Processing, and Data Visualization together in one integrated workflow.

---

## 📌 Table of Contents

- [Overview](#-overview)
- [Problem Statement](#-problem-statement)
- [Key Features](#-key-features)
- [Multimedia Capabilities](#-multimedia-capabilities)
- [How It Works](#-how-it-works)
- [System Architecture](#-system-architecture)
- [Technology Stack](#-technology-stack)
- [Project Structure](#-project-structure)
- [Getting Started](#-getting-started)
- [API Overview](#-api-overview)
- [Data and Nutrition Calculation](#-data-and-nutrition-calculation)
- [Testing](#-testing)
- [Limitations](#-limitations)
- [Future Improvements](#-future-improvements)
- [Team Members](#-team-members)

---

## 🎯 Overview

Traditional nutrition tracking often requires users to search for food items manually and enter them one by one. This can make meal logging inconvenient and time-consuming.

NutriTrack AI offers a multimodal alternative. Instead of relying on a single input method, users can choose how they want to describe a meal:

| Input Method | User Action | Processing Technology |
|---|---|---|
| 📷 Image | Upload a food photo | Computer Vision |
| 🎙️ Audio | Record or upload an English description | Speech Recognition + NLP |
| ⌨️ Text | Type a meal description | Natural Language Processing |

All three methods lead to a unified food review and nutrition calculation workflow.

**The main goal:** simplify food logging while keeping users in control of the final food selection and quantities.

## ❗ Problem Statement

Keeping track of daily nutrition can be difficult when food logging depends entirely on manual search and data entry.

Users may know what they ate but prefer different ways of communicating that information. Some find it easier to take a photo, others prefer describing their meals verbally, while some prefer typing.

A single-input nutrition application may not provide the flexibility these users need.

NutriTrack AI addresses this usability challenge through a multimodal system that converts different types of user input into structured food information.

It also addresses an important accuracy consideration: AI recognition alone should not determine the final nutritional result. Users can review detected food items, correct mistakes, and specify quantities before saving a meal.

## ✨ Key Features

### 👤 Personalized User Profile
- Create a personal nutrition profile.
- Enter age, gender, height, and weight.
- Select an activity level and nutrition goal.
- Calculate Basal Metabolic Rate (BMR).
- Estimate Total Daily Energy Expenditure (TDEE).
- Generate a daily calorie target.

### 🍽️ Multimodal Meal Logging
- Identify food from uploaded images.
- Convert English audio descriptions into text.
- Extract food items from written descriptions.
- Use one input method per meal.

### 🧠 AI-Assisted Food Processing
- Pretrained food image classification.
- Speech-to-text conversion using Faster-Whisper.
- Rule-based NLP food extraction.
- Food aliases and quantity detection.

### ⚖️ Food and Quantity Review
- Review detected food items.
- Edit food names.
- Add or remove food items.
- Enter quantities and supported units.
- Review the meal before nutrition calculation.

### 📊 Nutrition Dashboard
- Daily calorie goal.
- Consumed and remaining calories.
- Protein, carbohydrates, and fat tracking.
- Meal history and daily summaries.

### 💾 Meal Management
- Preview nutritional information.
- Confirm meals before saving.
- Store confirmed meal records in SQLite.

---

## 🎥 Multimedia Capabilities

NutriTrack AI uses different multimedia processing techniques depending on the selected input.

### 1. Computer Vision: Food Image Recognition

<details>
<summary><strong>Image processing pipeline</strong></summary>

1. The user uploads a food image.
2. The backend receives the uploaded file.
3. The image is processed and prepared for model input.
4. The image is resized to `256 × 256` pixels.
5. The image is converted into a NumPy array.
6. A pretrained food classification model generates predictions.
7. The system returns the top predictions and confidence scores.
8. The user reviews the detected food.

</details>

**Model:** `sirunchained/Food-101-image-classifier`

**Tools:** Keras, TensorFlow, Pillow, NumPy, Hugging Face Hub.

The project uses a pretrained model. It does not train a new image classification model from scratch.

### 2. Speech Recognition: Audio-to-Text

<details>
<summary><strong>Audio processing pipeline</strong></summary>

1. The user uploads an English audio recording describing a meal.
2. The backend receives the audio file.
3. Audio preprocessing is applied.
4. Stereo audio is converted to mono when necessary.
5. Audio is resampled to `16 kHz`.
6. Noise reduction is applied.
7. Faster-Whisper converts the recording into text.
8. The transcript is passed to the NLP food extraction module.
9. Extracted food items are returned for user review.

</details>

**Tools:** Faster-Whisper, Librosa, SoundFile, Noisereduce, NumPy.

**Model configuration:** `tiny.en`, CPU, INT8.

> Audio recordings are user inputs. Whisper is used for speech-to-text conversion, not as a chatbot.

### 3. Natural Language Processing: Food Extraction

NLP processes both typed descriptions and audio transcripts.

Example input:

`I ate two boiled eggs and one banana for breakfast.`

The processing pipeline includes:

- Text normalization.
- Number-word recognition.
- Food alias matching.
- Regular expression-based food extraction.
- Quantity and unit detection.

The output is a structured list of food items that can be reviewed and corrected by the user.

**Tools:** Python, Regular Expressions, JSON-based food aliases.

---

## 🔄 How It Works

The application follows a unified workflow regardless of the selected input modality.

```mermaid
flowchart TD
    A[Create User Profile] --> B[Calculate Daily Calorie Goal]
    B --> C[Select Meal Input Method]

    C --> D[Image]
    C --> E[Audio]
    C --> F[Text]

    D --> G[Food Image Recognition]
    E --> H[Audio Preprocessing]
    H --> I[Whisper Transcription]
    I --> J[NLP Extraction]
    F --> J

    G --> K[Detected Food Items]
    J --> K

    K --> L[Review and Edit Food Items]
    L --> M[Enter Food Quantities]
    M --> N[Nutrition Calculation]
    N --> O[Meal Preview]

    O --> P{Confirm Meal?}
    P -->|Yes| Q[Save to Database]
    P -->|Edit| L

    Q --> R[Update Dashboard]
```

### Workflow Explanation

| Stage | Description |
|---|---|
| 1. Profile | User enters personal and activity information. |
| 2. Goal Calculation | The system calculates BMR, TDEE, and the daily calorie target. |
| 3. Input Selection | User chooses image, audio, or text. |
| 4. Processing | The selected AI/NLP pipeline identifies food items. |
| 5. Review | User checks, edits, adds, or removes food items. |
| 6. Quantity Selection | User enters quantities and supported units. |
| 7. Calculation | The system calculates nutritional values. |
| 8. Preview | The user reviews the meal summary. |
| 9. Confirmation | The user confirms before the meal is saved. |
| 10. Dashboard | Daily nutrition information is updated. |

**User confirmation is essential:** model predictions and extracted quantities are not treated as final user-approved values.

---

## 🏗️ System Architecture

The project follows a frontend-backend architecture.

| Component | Responsibility |
|---|---|
| Frontend | User interaction, input selection, and result visualization |
| FastAPI Backend | API endpoints and application logic |
| Image Processing | Food image classification |
| Audio Processing | Audio preprocessing and speech transcription |
| NLP Module | Food name and quantity extraction |
| Nutrition Service | Nutritional value calculation |
| SQLite Database | User profiles and meal records |

The three input modalities are processed independently, then connected to a shared workflow for food review, quantity selection, nutrition calculation, and saving.

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Frontend | HTML5, CSS3, JavaScript |
| Backend | Python, FastAPI, Uvicorn |
| Computer Vision | TensorFlow, Keras, Pillow |
| Speech Recognition | Faster-Whisper |
| Audio Processing | Librosa, SoundFile, Noisereduce |
| NLP | Python, Regular Expressions |
| Data Processing | Pandas, NumPy |
| Database | SQLite |
| Model Hosting | Hugging Face Hub |
| Testing | Pytest, HTTPX |

---

## 📁 Project Structure

```text
Multimedia_project_V2/
│
├── ai/
│   ├── audio/
│   │   ├── food_aliases.json
│   │   ├── food_extraction.py
│   │   └── speech_recognition.py
│   │
│   └── image/
│       ├── food_recognition.py
│       ├── image_service.py
│       └── labels.json
│
├── backend/
│   ├── main.py
│   └── routes/
│       ├── profile.py
│       ├── image.py
│       ├── audio.py
│       ├── text.py
│       ├── meals.py
│       └── nutrition.py
│
├── database/
│   ├── db.py
│   ├── meal_service.py
│   └── schema.sql
│
├── data/
│   └── food_database.csv
│
├── frontend/
│   ├── index.html
│   ├── profile.html
│   ├── dashboard.html
│   ├── meal.html
│   ├── css/
│   └── js/
│
├── services/
│   ├── calorie_calculator.py
│   └── nutrition_service.py
│
├── tests/
│   └── test_meals_api.py
│
├── uploads/
├── requirements.txt
└── README.md
```

*This is a high-level view of the main project modules. Check the repository for the complete and latest file structure.*

---

## 🚀 Getting Started

Follow these instructions to run the project locally.

### Prerequisites

- Python installed on your computer.
- Git.
- Internet connection for downloading required packages and pretrained models.
- A Python version compatible with the project's installed dependencies.

### 1. Clone the Repository

```bash
git clone https://github.com/Habibas24/Multimedia_project_V2.git
```

```bash
cd Multimedia_project_V2
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

On macOS/Linux:

```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Start the Backend

Run this command from the project root:

```bash
uvicorn backend.main:app --reload
```

The backend will run at:

`http://127.0.0.1:8000`

Check the API health:

`http://127.0.0.1:8000/health`

Explore the interactive API documentation:

`http://127.0.0.1:8000/docs`

### 5. Start the Frontend

Open a second terminal:

```bash
cd frontend
```

Start a local development server:

```bash
python -m http.server 5500
```

Open the application:

`http://localhost:5500`

**Keep both servers running** while using the application.

### Local Configuration

The frontend currently uses:

```javascript
const API_BASE_URL = "http://127.0.0.1:8000";
```

The backend CORS configuration must allow the frontend origin. The current local development origins are:

- `http://localhost:5500`
- `http://127.0.0.1:5500`

If you change the frontend port or deploy the application, update the API URL and CORS configuration.

---

## 🔌 API Overview

The backend exposes REST API endpoints for profile management, multimodal processing, and meal tracking.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Backend health check |
| POST | `/profile` | Create a user profile |
| POST | `/analyze-image` | Analyze an uploaded food image |
| POST | `/analyze-audio` | Process audio and extract food items |
| POST | `/analyze-text` | Extract food items from text |
| POST | `/meals/preview` | Preview meal nutrition |
| POST | `/meals` | Save a confirmed meal |
| GET | `/meals/{user_id}/daily-summary` | Retrieve daily nutrition summary |
| GET | `/meals/{user_id}/history` | Retrieve meal history |

For detailed request parameters and response schemas, use the interactive Swagger documentation:

`http://127.0.0.1:8000/docs`

---

## 📊 Data and Nutrition Calculation

The nutrition service uses a food database containing nutritional information per 100 grams.

The nutritional values are calculated according to the selected food quantity:

\[
\text{Nutrient Amount} =
\frac{\text{Nutrient per 100g} \times \text{Quantity in grams}}{100}
\]

The application calculates:

- Calories (kcal)
- Protein (g)
- Carbohydrates (g)
- Fat (g)

### Quantity Handling

The system asks users to review and enter food quantities before calculating nutrition.

Where supported, food-specific unit conversions can convert familiar portions into grams. If a reliable conversion is unavailable, the quantity should be entered in grams.

This helps avoid treating an AI-generated quantity estimate as an exact measurement.

### Daily Calorie Estimation

The profile service uses the Mifflin-St Jeor equation to estimate Basal Metabolic Rate (BMR).

The estimated BMR is combined with an activity multiplier to calculate Total Daily Energy Expenditure (TDEE). The selected goal is then used to calculate a daily calorie target.

These values are estimates for general nutrition tracking, not medical recommendations.

---

## 🧪 Testing

The project uses Pytest to test backend functionality.

Run all tests:

```bash
pytest -v
```

Run the meal API tests:

```bash
pytest tests/test_meals_api.py -v
```

The existing meal API test coverage includes:

- Profile creation.
- Meal nutrition preview.
- Meal saving.
- Daily summary retrieval.
- Meal history retrieval.
- Unknown food handling.
- Invalid quantity validation.
- Empty meal validation.

Run tests in your local environment to verify the current repository version and installed dependencies.

---

## ⚠️ Limitations

- Image recognition is limited to the categories supported by the pretrained model.
- Not every recognized food category is necessarily available in the nutrition database.
- The current speech recognition configuration is intended for English audio.
- Audio and text extraction may require user corrections.
- Nutrition accuracy depends on the selected food and quantity.
- Initial model downloads require an internet connection.
- The current configuration is intended for local development.

NutriTrack AI is an educational nutrition tracking application. It does not diagnose medical conditions or replace professional medical or dietary advice.

---

## 🔮 Future Improvements

Potential improvements include:

- Expanding the food and nutrition database.
- Improving food-name matching and alias coverage.
- Supporting additional languages.
- Improving food portion estimation.
- Adding profile editing and more meal management features.
- Adding more automated tests for image, audio, and NLP processing.
- Improving dashboard analytics and long-term nutrition trends.
- Enhancing mobile responsiveness.
- Deploying the complete application online.
- Improving privacy, authentication, and production security.

---

## 👥 Team Members

Developed collaboratively by five students as part of the **Advanced Multimedia Course**.

| Member | Name |
|---|---|
| Member 1 | Habiba Hossam |
| Member 2 | Basmala Hussin |
| Member 3 | Habiba Adel |
| Member 4 | Habiba Ahmed |
| Member 5 | Roaa |

---

## 📚 Academic Context

**Project:** NutriTrack AI  
**Course:** Advanced Multimedia  
**Project Type:** Healthcare and Personal Wellness  
**Application Type:** Web-Based Multimodal Nutrition Tracking System

The project demonstrates how Computer Vision, Speech Recognition, Natural Language Processing, backend development, and data visualization can work together to solve a practical user-centered problem.

---

<p align="center">
  <strong>NutriTrack AI</strong><br>
  Better Food Awareness. Smarter Nutrition Tracking. 🍎
</p>

**Repository:** https://github.com/Habibas24/Multimedia_project_V2