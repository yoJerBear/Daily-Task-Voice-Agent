import asyncio
import tempfile
import unittest
from pathlib import Path

from providers.calendar_file import FileCalendarProvider


class TestFileCalendar(unittest.TestCase):
    def test_parses_meetings(self) -> None:
        content = """
meetings:
  - title: Sync
    start: "09:00"
    end: "09:30"
    recurring: true
    notes: Daily
"""
        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".yaml",
            delete=False,
            encoding="utf-8",
        ) as handle:
            handle.write(content)
            path = Path(handle.name)

        try:

            async def run() -> list[dict]:
                return await FileCalendarProvider(path).get_events("today")

            events = asyncio.run(run())
        finally:
            path.unlink(missing_ok=True)

        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["title"], "Sync")
        self.assertEqual(events[0]["start"], "09:00")
        self.assertTrue(events[0]["recurring"])
        self.assertEqual(events[0]["notes"], "Daily")


if __name__ == "__main__":
    unittest.main()
