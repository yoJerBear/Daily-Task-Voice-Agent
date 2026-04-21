from __future__ import annotations

from providers.base import TaskProvider


class NotionTaskProvider(TaskProvider):
    async def get_tasks(self, date: str) -> list[dict]:
        raise NotImplementedError(
            "NotionTaskProvider is not implemented yet. "
            "Use TASK_PROVIDER unset for stub behavior."
        )
