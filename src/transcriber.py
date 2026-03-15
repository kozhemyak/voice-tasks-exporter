import os
from pathlib import Path

from groq import Groq

_client = Groq(api_key=os.environ["GROQ_API_KEY"])
MODEL = "whisper-large-v3"


def transcribe(audio_path: Path) -> str:
    """Transcribe a voice message file and return the plain text."""
    with audio_path.open("rb") as f:
        response = _client.audio.transcriptions.create(
            model=MODEL,
            file=(audio_path.name, f),
            response_format="text",
        )
    return response.strip()
