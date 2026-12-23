import wave
import re

from pathlib import Path
from functools import lru_cache
from piper import PiperVoice


# Locate project root
BASE_DIR = Path(__file__).resolve().parent.parent

# Locate voice model
MODEL_PATH = BASE_DIR / "models" / "en_US-lessac-medium.onnx"


@lru_cache(maxsize=1)
def get_voice_model():

    # Load and cache the voice model
    return PiperVoice.load(str(MODEL_PATH))


def prepare_speech_text(text: str) -> str:

    # Remove Markdown symbols
    text = re.sub(r"[*#`]", "", text)

    # Remove unnecessary whitespace
    text = " ".join(text.split())

    return text


def synthesize_speech(text: str, output_path: str) -> str:

    # Clean the response
    clean_text = prepare_speech_text(text)

    if not clean_text:
        raise ValueError("No text provided")

    # Retrieve cached model
    voice = get_voice_model()

    # Create output file path
    path = Path(output_path)

    # Create output directory if it doesn't exist
    path.parent.mkdir(parents=True, exist_ok=True)

    # Generate audio
    with wave.open(str(path), "wb") as wav_file:

        voice.synthesize_wav(clean_text, wav_file)

    return str(path)


if __name__ == "__main__":

    answer = (
        "Hello! I am DeskPilot AI. "
        "You have eight remaining leaves."
    )

    audio_file = synthesize_speech(
        answer,
        "outputs/deskpilot_response.wav"
    )

    print("Audio generated:", audio_file)