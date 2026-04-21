from __future__ import annotations

import logging
import os
from pathlib import Path

import yaml

from providers.base import CalendarProvider

logger = logging.getLogger(__name__)


def _project_root() -> Path:
    return Path(__file__).resolve().parent.parent


class FileCalendarProvider(CalendarProvider):
    """Loads today's meetings from a YAML file you edit by hand."""

    def __init__(self, path: str | Path | None = None) -> None:
        default = _project_root() / "user_schedule.yaml"
        self._path = Path(path or os.getenv("USER_SCHEDULE_FILE", str(default)))

    async def get_events(self, date: str) -> list[dict]:
        _ = date
        if not self._path.is_file():
            logger.warning("Schedule file not found: %s — using no meetings", self._path)
            return []

        try:
            raw = yaml.safe_load(self._path.read_text(encoding="utf-8")) or {}
        except yaml.YAMLError as exc:
            logger.error("Invalid YAML in %s: %s", self._path, exc)
            return []

        meetings = raw.get("meetings")
        if not meetings:
            return []
        if not isinstance(meetings, list):
            logger.warning("'meetings' in %s must be a list", self._path)
            return []

        out: list[dict] = []
        for item in meetings:
            if not isinstance(item, dict):
                continue
            try:
                title = str(item["title"]).strip()
                start = str(item["start"]).strip()
                end = str(item["end"]).strip()
            except KeyError:
                logger.warning("Skipping row missing title/start/end: %s", item)
                continue
            if not title or not start or not end:
                continue
            notes = item.get("notes")
            recurring = bool(item.get("recurring", False))
            out.append(
                {
                    "title": title,
                    "start": start,
                    "end": end,
                    "recurring": recurring,
                    "notes": str(notes).strip() if notes is not None else None,
                }
            )
        return out
