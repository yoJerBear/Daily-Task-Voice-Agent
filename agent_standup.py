from __future__ import annotations

from pathlib import Path

from dotenv import load_dotenv

# Load before any module that reads os.environ (e.g. config).
_root = Path(__file__).resolve().parent
load_dotenv(_root / ".env.local")
load_dotenv(_root / ".env")

import argparse
import asyncio
from datetime import date, datetime

from models.standup_summary import StandupSummary
from prompts.system_prompt import build_system_prompt
from tools.calendar_tools import get_calendar_events, get_tasks
from tools.scheduling_tools import get_open_time_blocks
from tools.summary_tools import save_standup_summary


def _split_items(raw: str) -> list[str]:
    parts = [item.strip() for item in raw.split(",")]
    return [item for item in parts if item]


async def run_console_session() -> None:
    print("Daily Task Voice Agent")
    print("----------------------")
    print(
        "Note: Your saved summary will only be as detailed as what you type here — "
        "vague answers make a short review."
    )
    print()

    started_at = datetime.now()
    summary = StandupSummary(date=date.today().isoformat())

    events = await get_calendar_events("today")
    tasks = await get_tasks("today")
    open_blocks = get_open_time_blocks(events)

    summary.meetings = events
    summary.focus_blocks = open_blocks

    system_prompt = build_system_prompt(events=events, tasks=tasks, date=summary.date)
    print("\n[system prompt loaded]")
    print(system_prompt)

    print("\nPhase 1/5 - Morning check-in (you)")
    energy = input("How is your energy today? (high/medium/low): ").strip().lower()
    summary.energy = energy if energy in {"high", "medium", "low"} else "unknown"

    print("\nPhase 2/5 - Yesterday (your take)")
    completed = input("What felt done or moved forward yesterday? (comma-separated): ").strip()
    blockers = input("What felt stuck or heavy? (comma-separated or empty): ").strip()
    carry_overs = input("Anything you want to carry into today? (comma-separated): ").strip()
    summary.completed = _split_items(completed)
    summary.blockers = _split_items(blockers)
    summary.carry_overs = _split_items(carry_overs)

    print("\nPhase 3/5 - Time and calendar")
    if events:
        print("Meetings today:")
        for event in events:
            recurring = " (recurring)" if event.get("recurring") else ""
            print(f"- {event['start']}-{event['end']}: {event['title']}{recurring}")
    else:
        print("No meetings scheduled.")

    if tasks:
        print("Flagged tasks:")
        for task in tasks:
            print(f"- {task['title']} ({task.get('source', 'unknown')})")

    print("\nPhase 4/5 - Today's priorities")
    priorities = input("What are your top 2-3 priorities today? (comma-separated): ").strip()
    summary.top_priorities = _split_items(priorities)
    if open_blocks:
        print("Suggested open focus blocks:")
        anchor = summary.top_priorities[0] if summary.top_priorities else "Top priority"
        for idx, block in enumerate(open_blocks):
            if idx == 0:
                block["anchor"] = anchor
            print(f"- {block['start']}-{block['end']} ({block['duration_minutes']} min)")

    print("\nPhase 5/5 - Wrap-up and save")
    print("Recap:")
    print(f"- Energy: {summary.energy}")
    print(f"- Priorities: {', '.join(summary.top_priorities) if summary.top_priorities else 'None'}")
    confirm = input("Save and close? (y/n): ").strip().lower()
    if confirm != "y":
        print("Session not saved. Exiting.")
        return

    summary.session_seconds = int((datetime.now() - started_at).total_seconds())
    output_path = await save_standup_summary(summary.as_dict())
    print(f"Summary saved: {output_path}")
    print("You are set. Have a great day.")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", nargs="?", default="console")
    args = parser.parse_args()

    if args.mode != "console":
        raise SystemExit(
            "Use: python agent_standup.py console  (text)  or  python agent_standup_voice.py dev  (voice)"
        )

    asyncio.run(run_console_session())


if __name__ == "__main__":
    main()
