from __future__ import annotations

from providers.base import SummaryDispatcher


class LocalSummaryDispatcher(SummaryDispatcher):
    async def dispatch(self, summary: dict, markdown: str) -> None:
        # Local file write is handled before dispatch in summary tools.
        # This dispatcher is intentionally a no-op marker.
        _ = summary
        _ = markdown
