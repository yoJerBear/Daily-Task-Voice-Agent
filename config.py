from __future__ import annotations

import os


def get_calendar_provider():
    kind = os.getenv("CALENDAR_PROVIDER", "file").lower()
    if kind == "google":
        from providers.calendar_google import GoogleCalendarProvider

        return GoogleCalendarProvider()
    if kind == "mock":
        from providers.calendar_mock import MockCalendarProvider

        return MockCalendarProvider()

    from providers.calendar_file import FileCalendarProvider

    return FileCalendarProvider()


def get_task_provider():
    provider = os.getenv("TASK_PROVIDER", "").lower()
    if provider == "notion":
        from providers.tasks_notion import NotionTaskProvider

        return NotionTaskProvider()
    if provider == "linear":
        from providers.tasks_linear import LinearTaskProvider

        return LinearTaskProvider()
    if provider == "jira":
        from providers.tasks_jira import JiraTaskProvider

        return JiraTaskProvider()

    from providers.tasks_stub import StubTaskProvider

    return StubTaskProvider()


def get_summary_dispatchers():
    from providers.dispatcher_local import LocalSummaryDispatcher

    dispatchers = [LocalSummaryDispatcher()]

    if os.getenv("SLACK_WEBHOOK_URL"):
        from providers.dispatcher_slack import SlackSummaryDispatcher

        dispatchers.append(SlackSummaryDispatcher())
    if os.getenv("NOTION_API_KEY") and os.getenv("NOTION_SUMMARY_PAGE_ID"):
        from providers.dispatcher_notion import NotionSummaryDispatcher

        dispatchers.append(NotionSummaryDispatcher())

    return dispatchers


def get_output_dir() -> str:
    return os.getenv("SUMMARY_OUTPUT_DIR", "./summaries")
