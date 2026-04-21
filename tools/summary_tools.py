from __future__ import annotations

from datetime import datetime
from pathlib import Path

from config import get_output_dir, get_summary_dispatchers


def render_summary_markdown(summary: dict) -> str:
    meetings_rows = []
    for meeting in summary.get("meetings", []):
        notes = meeting.get("notes") or "-"
        recurring = "recurring" if meeting.get("recurring") else "-"
        meetings_rows.append(
            f"| {meeting['start']} | {meeting['title']} | {meeting['end']} | {recurring}; {notes} |"
        )
    meetings_table = "\n".join(meetings_rows) if meetings_rows else "| - | No meetings | - | - |"

    focus_rows = []
    for block in summary.get("focus_blocks", []):
        anchor = block.get("anchor") or "-"
        focus_rows.append(
            f"| {block['start']}-{block['end']} | {block['duration_minutes']} min | {anchor} |"
        )
    focus_table = "\n".join(focus_rows) if focus_rows else "| - | - | - |"

    priorities = summary.get("top_priorities", [])
    priorities_block = "\n".join(
        [f"{idx}. {item}" for idx, item in enumerate(priorities, start=1)]
    ) or "1. No priorities captured"

    completed = "\n".join([f"- {item}" for item in summary.get("completed", [])]) or "- None"
    blockers = "\n".join([f"- {item}" for item in summary.get("blockers", [])]) or "- None"
    carry_overs = (
        "\n".join([f"- {item}" for item in summary.get("carry_overs", [])]) or "- None"
    )

    return f"""# Daily Task Voice Agent - {summary.get("date", "Unknown date")}

**Energy:** {summary.get("energy", "unknown")}

## Yesterday
### Completed
{completed}

### Blockers
{blockers}

### Carry Overs
{carry_overs}

---

## Today's Meetings
| Start | Meeting | End | Notes |
|------|---------|-----|-------|
{meetings_table}

## Focus Blocks
| Window | Duration | Anchored To |
|--------|----------|-------------|
{focus_table}

---

## Today's Top Priorities
{priorities_block}

---

*Session generated at {datetime.now().strftime("%H:%M:%S")}*
"""


async def dispatch_summary(summary: dict, markdown: str) -> None:
    dispatchers = get_summary_dispatchers()
    for dispatcher in dispatchers:
        try:
            await dispatcher.dispatch(summary, markdown)
        except Exception as exc:  # noqa: BLE001
            print(f"[warn] Dispatcher failed ({dispatcher.__class__.__name__}): {exc}")


async def save_standup_summary(summary: dict) -> str:
    output_dir = Path(get_output_dir())
    output_dir.mkdir(parents=True, exist_ok=True)
    filename = f"standup_{summary.get('date', datetime.now().date().isoformat())}.md"
    destination = output_dir / filename

    markdown = render_summary_markdown(summary)
    destination.write_text(markdown, encoding="utf-8")
    await dispatch_summary(summary, markdown)
    return str(destination)
