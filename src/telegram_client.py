import os
import tempfile
from datetime import datetime
from pathlib import Path

from telethon import TelegramClient
from telethon.tl.types import DocumentAttributeAudio


API_ID = int(os.environ["TELEGRAM_API_ID"])
API_HASH = os.environ["TELEGRAM_API_HASH"]
SESSION_FILE = "telegram"  # creates telegram.session in the current directory


def _is_voice_message(message) -> bool:
    if not message.document:
        return False
    for attr in message.document.attributes:
        if isinstance(attr, DocumentAttributeAudio) and attr.voice:
            return True
    return False


async def fetch_voice_messages(
    chat: str,
    limit: int,
    skip_ids: set[int],
    since_date: datetime | None = None,
) -> list[tuple[int, datetime, Path]]:
    """Return list of (message_id, date, tmp_audio_path) for unprocessed voice messages."""
    results = []

    async with TelegramClient(SESSION_FILE, API_ID, API_HASH) as client:
        collected = 0
        async for message in client.iter_messages(chat, limit=None):
            if collected >= limit:
                break
            if since_date and message.date.replace(tzinfo=None) < since_date.replace(tzinfo=None):
                break  # messages are returned newest-first; stop when older than since_date
            if message.id in skip_ids:
                continue
            if not _is_voice_message(message):
                continue

            suffix = ".ogg"
            tmp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
            tmp.close()
            audio_path = Path(tmp.name)

            await client.download_media(message, file=str(audio_path))
            results.append((message.id, message.date, audio_path))
            collected += 1

    return results
