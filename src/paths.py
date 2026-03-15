import os
from pathlib import Path


def get_output_dir() -> Path:
    path = Path(os.environ.get("OUTPUT_DIR", "~/voice-tasks")).expanduser()
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_state_dir() -> Path:
    path = get_output_dir() / "state"
    path.mkdir(parents=True, exist_ok=True)
    return path
