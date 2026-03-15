import re
from pathlib import Path

from src.analyzer import TaskAnalysis


def _safe_filename(title: str) -> str:
    """Strip characters unsafe for filenames."""
    return re.sub(r'[<>:"/\\|?*]', "", title).strip()


def write_task_file(task: TaskAnalysis, output_dir: Path) -> Path:
    """Render task as Markdown and write to output_dir. Returns the file path."""
    date_str = task.date.strftime("%Y-%m-%d")
    filename = f"{date_str} {_safe_filename(task.title)}.md"
    filepath = output_dir / filename

    plan_lines = "\n".join(f"{i + 1}. {step}" for i, step in enumerate(task.plan))
    tags_line = " ".join(f"`{tag}`" for tag in task.tags)

    content = f"""\
# {task.title}
- **Date:** {date_str}
- **Source:** Telegram voice
- **Category:** {task.category}
- **Tags:** {tags_line}

## Transcript

{task.transcript}


## Analysis

{task.analysis}

## Plan

{plan_lines}

"""

    filepath.write_text(content, encoding="utf-8")
    return filepath
