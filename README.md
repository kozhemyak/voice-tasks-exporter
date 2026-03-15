# Voice Tasks Exporter

> This is NOT production ready.

A CLI tool that fetches Telegram voice messages, transcribes them with Groq Whisper, and turns them into rich, structured Markdown task/idea files using LLM analysis.

## What it does

1. **Fetches** new voice messages from a Telegram chat (Saved Messages by default)
2. **Transcribes** audio using Groq's Whisper large-v3 model
3. **Analyzes** the transcript with Groq LLaMA 3.3-70B — extracting title, category, tags, a rich analysis, and a concrete action plan
4. **Saves** a formatted Markdown file per message to a local output directory
5. **Tracks** processed message IDs and a date checkpoint to avoid reprocessing on subsequent runs

## Output format

Each voice message produces a file named `YYYY-MM-DD Short Title of Idea.md`:

```markdown
# Automate Morning Standup Reports
- **Date:** 2026-03-15
- **Source:** Telegram voice
- **Category:** Work & Coding
- **Tags:** `automation` `standup` `slack`

## Transcript
...raw transcribed text...

## Analysis
...enriched idea description, potential, comparisons, feasibility verdict...

## Plan
1. Define the standup format and target channel
2. Connect to task tracker API
...
```

## Requirements

- Python 3.11+
- [Groq API key](https://console.groq.com) — for both transcription and analysis
- [Telegram API credentials](https://my.telegram.org/apps) — `api_id` and `api_hash`

## Setup

```bash
git clone <repo>
cd voice-tasks-exporter

python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# Fill in TELEGRAM_API_ID, TELEGRAM_API_HASH, GROQ_API_KEY
```

## Configuration

Edit `.env`:

| Variable | Description | Default |
|---|---|---|
| `TELEGRAM_API_ID` | Telegram app ID | required |
| `TELEGRAM_API_HASH` | Telegram app hash | required |
| `GROQ_API_KEY` | Groq API key | required |
| `TELEGRAM_CHAT` | Chat to scan (`me` = Saved Messages) | `me` |
| `OUTPUT_DIR` | Where to save Markdown files | `~/voice-tasks` |
| `SCAN_FROM_DATE` | Only scan messages on or after this date (`YYYY-MM-DD`) | all history |
| `ANALYSIS_LANGUAGE` | Language for analysis output | `English` |

## Usage

```bash
# Scan for new voice messages (up to 50 per run)
python main.py scan

# Limit to 5 messages
python main.py scan --limit 5

# Scan a specific chat instead of Saved Messages
python main.py scan --chat @username
```

On first run, Telethon will prompt for your phone number and a confirmation code to create a `.session` file.

## State & checkpointing

Processed message IDs are stored in `~/.voice_tasks_state.json`. A date checkpoint is also saved after each fully successful run — subsequent runs only fetch messages newer than that date. Failed messages are retried on the next run (checkpoint is not advanced if any message fails).

## Security

- `.env` and `*.session` files are gitignored — never commit them
- No server, no database — fully local execution
- This is NOT production ready
- This is for local testing only
