
from fastapi import APIRouter, UploadFile, File, HTTPException
from pathlib import Path
import shutil
import uuid

from ai.audio.speech_recognition import transcribe_audio
from ai.audio.food_extraction import extract_food_items

router = APIRouter()

UPLOAD_DIR = Path("uploads/audio")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {".wav", ".mp3", ".m4a", ".ogg", ".flac"}


@router.post("/analyze-audio")
async def analyze_audio(file: UploadFile = File(...)):

    file_extension = Path(file.filename).suffix.lower()

    if file_extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported audio format"
        )

    audio_path = UPLOAD_DIR / f"{uuid.uuid4()}{file_extension}"

    try:
        with audio_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        transcript = transcribe_audio(str(audio_path))

        if not transcript.strip():
            raise HTTPException(
                status_code=400,
                detail="No speech detected in audio"
            )

        food_items = extract_food_items(transcript)

        return {
            "transcript": transcript,
            "food_items": food_items
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Audio processing failed: {str(error)}"
        )

    finally:
        if audio_path.exists():
            audio_path.unlink()
