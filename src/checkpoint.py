import json
from datetime import datetime
from pathlib import Path

from src.paths import get_state_dir


def _checkpoint_file() -> Path:
    return get_state_dir() / "checkpoint.json"


def load() -> datetime | None:
    """Return the last successfully checkpointed date, or None if not set."""
    f = _checkpoint_file()
    if not f.exists():
        return None
    raw = json.loads(f.read_text()).get("last_processed_date")
    if not raw:
        return None
    return datetime.fromisoformat(raw)


def save(date: datetime):
    """Persist the checkpoint date."""
    _checkpoint_file().write_text(
        json.dumps({"last_processed_date": date.isoformat()}, indent=2)
    )
