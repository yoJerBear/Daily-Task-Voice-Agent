from __future__ import annotations

from providers.base import CalendarProvider


class GoogleCalendarProvider(CalendarProvider):
    async def get_events(self, date: str) -> list[dict]:
        raise NotImplementedError(
            "GoogleCalendarProvider is not implemented yet. "
            "Set CALENDAR_PROVIDER to an empty value to use mock data."
        )
