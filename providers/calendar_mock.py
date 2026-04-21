from __future__ import annotations

from providers.base import CalendarProvider


class MockCalendarProvider(CalendarProvider):
    async def get_events(self, date: str) -> list[dict]:
        return [
            {
                "title": "Team Sync",
                "start": "09:00",
                "end": "09:30",
                "recurring": True,
                "notes": None,
            },
            {
                "title": "1:1 with Manager",
                "start": "13:00",
                "end": "13:30",
                "recurring": True,
                "notes": "Discuss goals and blockers",
            },
            {
                "title": "Design Review",
                "start": "15:30",
                "end": "16:30",
                "recurring": False,
                "notes": None,
            },
        ]
