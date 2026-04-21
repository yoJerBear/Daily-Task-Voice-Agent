from __future__ import annotations

from providers.base import TaskProvider


class StubTaskProvider(TaskProvider):
    async def get_tasks(self, date: str) -> list[dict]:
        return []
