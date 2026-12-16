# Audio Processing & Food Extraction

## Overview
This module allows users to describe their meals using English audio recordings. It converts speech into text and extracts food names, quantities, and units using NLP techniques.

## Files

- `speech_recognition.py`: Uses Faster-Whisper (`tiny.en`) to convert English audio into text. It also applies noise reduction and audio preprocessing.
- `food_extraction.py`: Extracts food names, quantities, and measurement units from the transcript using regular expressions and predefined food aliases.
- `food_aliases.json`: Contains alternative names for supported food items to improve food matching.

## Processing Pipeline

1. Receive an audio file.
2. Reduce background noise and preprocess the audio.
3. Convert speech into English text using Faster-Whisper.
4. Pass the transcript to the NLP extraction module.
5. Identify food names, quantities, and units.
6. Return structured food information.

## Example

**Input Transcript:**

"For breakfast, I ate two boiled eggs, one slice of toast and one banana. For lunch, I had 150 grams of grilled chicken."

**Output:**

```python
[
    {"food": "grilled chicken", "quantity": 150.0, "unit": "grams"},
    {"food": "boiled egg", "quantity": 2.0, "unit": "serving"},
    {"food": "banana", "quantity": 1.0, "unit": "serving"},
    {"food": "bread", "quantity": 1.0, "unit": "slice"}
]
```

*Note: The current extraction logic uses `serving` as the default unit when no explicit measurement unit is detected.*

## Technologies

- Python
- Faster-Whisper (Tiny English model)
- NoiseReduce
- SoundFile
- Librosa
- NumPy
- Regular Expressions (Regex)
- JSON

## Running the Modules

Run commands from the project root directory:

```bash
python -m ai.audio.speech_recognition
```

```bash
python -m ai.audio.food_extraction
```

## Notes

- The speech recognition model is pretrained; no model training is performed by the team.
- Audio input currently supports English speech.
- Food extraction uses predefined aliases and rule-based NLP.
- Extracted results should be reviewed and confirmed by the user before nutrition calculation.
- This module focuses on food identification and quantity extraction, not calorie calculation.