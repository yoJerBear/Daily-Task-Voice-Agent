from __future__ import annotations

from providers.base import TaskProvider


class LinearTaskProvider(TaskProvider):
    async def get_tasks(self, date: str) -> list[dict]:
        raise NotImplementedError(
            "LinearTaskProvider is not implemented yet. "
            "Use TASK_PROVIDER unset for stub behavior."
        )
