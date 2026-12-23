
from pathlib import Path
from urllib.request import urlretrieve

from vector_store import create_vector_store
from speech_to_text import get_whisper_model


BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_DIR = BASE_DIR / "models"

VOICE_MODEL = "en_US-lessac-medium.onnx"

MODEL_URL = (
    "https://huggingface.co/rhasspy/piper-voices/"
    "resolve/main/en/en_US/lessac/medium/"
)


def download_voice_models():

    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    files = [
        VOICE_MODEL,
        VOICE_MODEL + ".json"
    ]

    for filename in files:

        destination = MODEL_DIR / filename

        if destination.is_file() and destination.stat().st_size > 0:

            print(f"Already available: {filename}")
            continue

        print(f"Downloading: {filename}")

        temporary_path = destination.with_suffix(
            destination.suffix + ".part"
        )

        urlretrieve(
            MODEL_URL + filename,
            temporary_path
        )

        temporary_path.replace(destination)

    print("Piper voice models ready.")


def initialize_vector_database():

    print("Initializing ChromaDB...")

    vector_store = create_vector_store()

    total_chunks = len(vector_store.get()["ids"])

    print(f"Stored chunks: {total_chunks}")

    if total_chunks == 0:
        raise RuntimeError("Vector database is empty")


def initialize_whisper():

    print("Initializing Whisper model...")

    get_whisper_model()

    print("Whisper model ready.")


if __name__ == "__main__":

    download_voice_models()

    initialize_vector_database()

    initialize_whisper()

    print("DeskPilot initialization completed.")
