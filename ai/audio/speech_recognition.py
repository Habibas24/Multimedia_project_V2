
from faster_whisper import WhisperModel
import noisereduce as nr
import soundfile as sf
import librosa
import numpy as np
import tempfile
import os


# Load the English speech recognition model
model = WhisperModel(
    "tiny.en",
    device="cpu",
    compute_type="int8"
)


def reduce_noise(audio_path):
    """
    Reduce background noise from an audio file.
    Returns the path of the cleaned audio file.
    """

    # Read audio file
    audio, sample_rate = sf.read(audio_path)

    # Convert stereo to mono
    if audio.ndim > 1:
        audio = np.mean(audio, axis=1)

    # Resample audio to 16000 Hz
    if sample_rate != 16000:
        audio = librosa.resample(
            audio,
            orig_sr=sample_rate,
            target_sr=16000
        )
        sample_rate = 16000

    # Reduce background noise
    cleaned_audio = nr.reduce_noise(
        y=audio,
        sr=sample_rate,
        stationary=False
    )

    # Create temporary WAV file
    fd, temp_path = tempfile.mkstemp(suffix=".wav")
    os.close(fd)

    try:
        sf.write(
            temp_path,
            cleaned_audio,
            sample_rate
        )
    except Exception:
        if os.path.exists(temp_path):
            os.remove(temp_path)
        raise

    return temp_path


def transcribe_audio(audio_path):
    """
    Reduce background noise and convert English speech into text.
    """

    cleaned_path = None

    try:
        # Step 1: Noise Reduction
        cleaned_path = reduce_noise(audio_path)

        # Step 2: Speech Recognition
        segments, info = model.transcribe(
            cleaned_path,
            beam_size=5,
            language="en",
            vad_filter=True
        )

        # Extract transcript
        transcript = " ".join(
            segment.text.strip()
            for segment in segments
        )

        return transcript

    finally:
        # Delete temporary cleaned audio file
        if cleaned_path and os.path.exists(cleaned_path):
            try:
                os.remove(cleaned_path)
            except PermissionError:
                print("Warning: Temporary audio file could not be deleted.")


if __name__ == "__main__":

    audio_path = "uploads/audio/test.wav"

    try:
        result = transcribe_audio(audio_path)
        print("Transcription:", result)

    except FileNotFoundError:
        print("Error: Audio file not found:", audio_path)

    except Exception as error:
        print("Audio Processing Error:", error)
