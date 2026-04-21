from __future__ import annotations

from providers.base import TaskProvider


class JiraTaskProvider(TaskProvider):
    async def get_tasks(self, date: str) -> list[dict]:
        raise NotImplementedError(
            "JiraTaskProvider is not implemented yet. "
            "Use TASK_PROVIDER unset for stub behavior."
        )
