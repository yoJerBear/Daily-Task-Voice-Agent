from __future__ import annotations

from config import get_calendar_provider, get_task_provider


async def get_calendar_events(date: str = "today") -> list[dict]:
    provider = get_calendar_provider()
    return await provider.get_events(date)


async def get_tasks(date: str = "today") -> list[dict]:
    provider = get_task_provider()
    return await provider.get_tasks(date)
