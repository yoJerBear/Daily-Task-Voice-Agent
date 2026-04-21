from __future__ import annotations

from providers.base import SummaryDispatcher


class NotionSummaryDispatcher(SummaryDispatcher):
    async def dispatch(self, summary: dict, markdown: str) -> None:
        raise NotImplementedError(
            "NotionSummaryDispatcher is not implemented yet. "
            "Unset NOTION_API_KEY/NOTION_SUMMARY_PAGE_ID to disable it."
        )
