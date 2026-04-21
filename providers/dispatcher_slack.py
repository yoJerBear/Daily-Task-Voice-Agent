from __future__ import annotations

from providers.base import SummaryDispatcher


class SlackSummaryDispatcher(SummaryDispatcher):
    async def dispatch(self, summary: dict, markdown: str) -> None:
        raise NotImplementedError(
            "SlackSummaryDispatcher is not implemented yet. "
            "Remove SLACK_WEBHOOK_URL to disable it."
        )
