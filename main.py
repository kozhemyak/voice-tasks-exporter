import asyncio
import os
from datetime import datetime

import click
from dotenv import load_dotenv

load_dotenv()


def _parse_env_date() -> datetime | None:
    """Parse SCAN_FROM_DATE from .env as the fallback start date."""
    raw = os.environ.get("SCAN_FROM_DATE", "").strip()
    if not raw:
        return None
    try:
        return datetime.strptime(raw, "%Y-%m-%d")
    except ValueError:
        raise SystemExit(f"Invalid SCAN_FROM_DATE format: '{raw}'. Expected YYYY-MM-DD.")


@click.group()
def cli():
    """Voice Tasks Exporter — turn Telegram voice messages into structured task files."""


@cli.command()
@click.option("--chat", default=None, help="Telegram chat to scan (overrides TELEGRAM_CHAT in .env)")
@click.option("--limit", default=50, show_default=True, help="Max number of voice messages to process per run")
def scan(chat: str | None, limit: int):
    """Scan Telegram voice messages and generate Markdown task files."""
    from src.telegram_client import fetch_voice_messages
    from src.transcriber import transcribe
    from src.analyzer import analyze
    from src.md_writer import write_task_file
    from src.state import State
    from src.logger import get_logger
    from src.paths import get_output_dir
    from src import checkpoint

    log = get_logger()

    chat_target = chat or os.environ.get("TELEGRAM_CHAT", "me")
    output_dir = get_output_dir()

    # Determine since_date: checkpoint takes priority over SCAN_FROM_DATE
    since_date = checkpoint.load() or _parse_env_date()

    if since_date:
        source = "checkpoint" if checkpoint.load() else "SCAN_FROM_DATE"
        log.info(f"Starting scan from {since_date.date()} (source: {source})")
    else:
        log.info("Starting scan with no date filter (full history)")

    log.info(f"Chat: '{chat_target}', limit: {limit}")

    state = State()

    async def run():
        messages = await fetch_voice_messages(
            chat_target,
            limit=limit,
            skip_ids=state.processed_ids,
            since_date=since_date,
        )
        if not messages:
            log.info("No new voice messages found.")
            return

        log.info(f"Found {len(messages)} new voice message(s). Processing...")

        failed_count = 0
        newest_date = None

        for msg_id, date, audio_path in messages:
            log.info(f"[{date.date()}] message {msg_id} — transcribing...")
            try:
                transcript = transcribe(audio_path)
                log.debug(f"Transcript snippet: {transcript[:120]}")

                log.info(f"[{date.date()}] message {msg_id} — analyzing with Groq...")
                task = analyze(transcript, date)

                filepath = write_task_file(task, output_dir)
                log.info(f"[{date.date()}] message {msg_id} — saved: {filepath.name}")

                state.mark_success(msg_id, date, filepath.name)

                if newest_date is None or date > newest_date:
                    newest_date = date
            except Exception as exc:
                log.error(f"[{date.date()}] message {msg_id} — FAILED: {exc}")
                state.mark_failed(msg_id, date, str(exc))
                failed_count += 1
            finally:
                audio_path.unlink(missing_ok=True)

        total = len(messages)
        success_count = total - failed_count

        if failed_count == 0 and newest_date is not None:
            checkpoint.save(newest_date)
            log.info(
                f"All {total} message(s) processed successfully. "
                f"Checkpoint updated to {newest_date.date()}."
            )
        else:
            log.warning(
                f"{success_count}/{total} message(s) succeeded, {failed_count} failed. "
                f"Checkpoint NOT updated — failed messages will be retried next run."
            )

        log.info(f"Done. Files saved to: {output_dir}")

    asyncio.run(run())


if __name__ == "__main__":
    cli()
