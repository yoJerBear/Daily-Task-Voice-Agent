from __future__ import annotations

from abc import ABC, abstractmethod


class CalendarProvider(ABC):
    @abstractmethod
    async def get_events(self, date: str) -> list[dict]:
        raise NotImplementedError


class TaskProvider(ABC):
    @abstractmethod
    async def get_tasks(self, date: str) -> list[dict]:
        raise NotImplementedError


class SummaryDispatcher(ABC):
    @abstractmethod
    async def dispatch(self, summary: dict, markdown: str) -> None:
        raise NotImplementedError
