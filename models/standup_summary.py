from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date


@dataclass
class StandupSummary:
    date: str = field(default_factory=lambda: date.today().isoformat())
    energy: str = "unknown"
    completed: list[str] = field(default_factory=list)
    blockers: list[str] = field(default_factory=list)
    carry_overs: list[str] = field(default_factory=list)
    meetings: list[dict] = field(default_factory=list)
    focus_blocks: list[dict] = field(default_factory=list)
    top_priorities: list[str] = field(default_factory=list)
    session_seconds: int = 0

    def as_dict(self) -> dict:
        return {
            "date": self.date,
            "energy": self.energy,
            "completed": self.completed,
            "blockers": self.blockers,
            "carry_overs": self.carry_overs,
            "meetings": self.meetings,
            "focus_blocks": self.focus_blocks,
            "top_priorities": self.top_priorities,
            "session_seconds": self.session_seconds,
        }
