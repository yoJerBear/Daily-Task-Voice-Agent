from __future__ import annotations

from datetime import datetime


def _to_minutes(hhmm: str) -> int:
    dt = datetime.strptime(hhmm, "%H:%M")
    return dt.hour * 60 + dt.minute


def _to_hhmm(total_minutes: int) -> str:
    hour = total_minutes // 60
    minute = total_minutes % 60
    return f"{hour:02d}:{minute:02d}"


def get_open_time_blocks(
    events: list[dict],
    workday_start: str = "09:00",
    workday_end: str = "18:00",
    min_duration_minutes: int = 30,
) -> list[dict]:
    day_start = _to_minutes(workday_start)
    day_end = _to_minutes(workday_end)
    if day_end <= day_start:
        raise ValueError("workday_end must be after workday_start")

    normalized = []
    for event in events:
        start = max(day_start, _to_minutes(event["start"]))
        end = min(day_end, _to_minutes(event["end"]))
        if end > start:
            normalized.append((start, end))

    normalized.sort(key=lambda item: item[0])

    merged = []
    for start, end in normalized:
        if not merged or start > merged[-1][1]:
            merged.append([start, end])
        else:
            merged[-1][1] = max(merged[-1][1], end)

    blocks = []
    cursor = day_start
    for start, end in merged:
        if start - cursor >= min_duration_minutes:
            blocks.append(
                {
                    "start": _to_hhmm(cursor),
                    "end": _to_hhmm(start),
                    "duration_minutes": start - cursor,
                }
            )
        cursor = max(cursor, end)

    if day_end - cursor >= min_duration_minutes:
        blocks.append(
            {
                "start": _to_hhmm(cursor),
                "end": _to_hhmm(day_end),
                "duration_minutes": day_end - cursor,
            }
        )

    return blocks
