import json
from datetime import datetime, timezone
from pathlib import Path

from src.paths import get_state_dir


def _state_file() -> Path:
    return get_state_dir() / "state.json"


class State:
    def __init__(self):
        self._path = _state_file()
        self._data: dict = self._load()

    def _load(self) -> dict:
        if self._path.exists():
            return json.loads(self._path.read_text())
        return {"messages": {}}

    def _save(self):
        self._path.write_text(json.dumps(self._data, indent=2, ensure_ascii=False))

    @property
    def processed_ids(self) -> set[int]:
        """IDs of messages that were successfully processed (skip on re-run)."""
        return {
            int(k)
            for k, v in self._data["messages"].items()
            if v["status"] == "success"
        }

    def mark_success(self, message_id: int, message_date: datetime, output_file: str):
        self._data["messages"][str(message_id)] = {
            "status": "success",
            "message_date": message_date.isoformat(),
            "processed_at": datetime.now(timezone.utc).isoformat(),
            "output_file": output_file,
        }
        self._save()

    def mark_failed(self, message_id: int, message_date: datetime, error: str):
        self._data["messages"][str(message_id)] = {
            "status": "failed",
            "message_date": message_date.isoformat(),
            "processed_at": datetime.now(timezone.utc).isoformat(),
            "error": error,
        }
        self._save()
