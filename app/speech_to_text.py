
from faster_whisper import WhisperModel
from functools import lru_cache
from pathlib import Path


@lru_cache(maxsize=1)
def get_whisper_model():

    model = WhisperModel(
        "base",
        device="cpu",
        compute_type="int8"
    )

    return model


def transcribe_audio(audio_path: str) -> str:

    path = Path(audio_path)

    if not path.is_file():
        raise FileNotFoundError("Audio file not found")

    model = get_whisper_model()

    segments, info = model.transcribe(
        str(path),
        beam_size=5,
        vad_filter=True,
        language="en",
        initial_prompt=(
            "DeskPilot AI, NexaTech Solutions, "
            "HR policies, IT assets, employee ID, "
            "leave balance, password reset."
        )
    )

    transcript = " ".join(
        segment.text.strip()
        for segment in segments
    ).strip()

    return transcript


if __name__ == "__main__":

    audio_path = input(
        "Enter audio file path: "
    ).strip()

    transcript = transcribe_audio(audio_path)

    print("\nTranscription:", transcript)
