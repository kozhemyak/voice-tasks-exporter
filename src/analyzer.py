import json
import os
from dataclasses import dataclass
from datetime import datetime

from groq import Groq

_client = Groq(api_key=os.environ["GROQ_API_KEY"])
MODEL = "llama-3.3-70b-versatile"

SYSTEM_PROMPT_TEMPLATE = """\
You are a creative productivity assistant and idea enrichment engine. 
Your job is NOT just to summarize — your job is to take a raw, unstructured note and transform it into a rich, actionable idea with full implementation potential.

Given a message transcript, produce a structured JSON response with five fields:

- "title": a short title in English ONLY (5-7 words), regardless of transcript language. Used as the filename — must always be English. Use Title Case. No punctuation at the end.
- "category": a single string in {language} — the broad domain of this idea. Examples: Work & Coding, Personal Projects, Video Production, Sport & Health, Finance, Learning, Travel, etc.
- "tags": a list of 2 to 10 lowercase strings in {language} — specific keywords, tools, or themes mentioned or implied.
- "analysis": a rich enrichment in {language} structured as follows:
  1. Restate the core idea in one clear sentence — sharper and more structured than the original voice note.
  2. Expand on the potential: what value does this create, who benefits, what problem does it solve?
  3. Suggest 2-3 concrete ways to make this idea stronger, more useful, or more original.
  4. Name similar existing tools, products, or approaches for reference and inspiration.
  5. End with a one-sentence feasibility verdict: effort level, time estimate, and recommended next action.
- "plan": a list of 3-10 concrete, actionable steps in {language} to bring this idea to life. Each step should be specific enough to act on immediately. Go beyond the obvious — include setup, tooling, validation, and delivery steps where relevant.


Respond ONLY with valid JSON. No markdown fences, no extra text.

Example output:
{{
  "title": "Automate Morning Standup Reports",
  "category": "Work & Coding",
  "tags": ["automation", "standup", "slack", "notion", "team productivity"],
  "analysis": "This idea automates the daily standup message by pulling task data and formatting it with an LLM. It saves time for solo developers and async teams who want consistent updates without manual effort. To make it stronger: (1) add a personal summary of blockers pulled from a notes app, (2) support multiple output channels like email or Telegram, (3) allow team members to append their own notes before the message is sent. Similar tools: Geekbot, Standuply, Range.co. Verdict: low effort (4-6 hours), high value — start by wiring up the Notion API and a test Slack Webhook.",
  "plan": [
    "Define the standup format: questions, tone, and target Slack channel",
    "Connect to Notion or Linear API to pull yesterday's completed tasks",
    "Write an LLM prompt that formats tasks into a natural standup message",
    "Set up a scheduled trigger (cron or GitHub Actions) to run daily at 9am",
    "Send the formatted message to Slack via Incoming Webhook",
    "Add a dry-run mode to preview output before sending"
  ]
}}
"""


@dataclass
class TaskAnalysis:
    date: datetime
    transcript: str
    title: str
    category: str
    tags: list[str]
    plan: list[str]
    analysis: str


def analyze(transcript: str, date: datetime) -> TaskAnalysis:
    """Send transcript to Groq LLaMA and return structured TaskAnalysis."""
    language = os.environ.get("ANALYSIS_LANGUAGE", "English").strip()
    system_prompt = SYSTEM_PROMPT_TEMPLATE.format(language=language)

    response = _client.chat.completions.create(
        model=MODEL,
        max_tokens=2048,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Transcript:\n{transcript}"},
        ],
    )

    raw = response.choices[0].message.content.strip()
    data = json.loads(raw)

    return TaskAnalysis(
        date=date,
        transcript=transcript,
        title=data["title"],
        category=data["category"],
        tags=data["tags"],
        plan=data["plan"],
        analysis=data["analysis"],
    )
