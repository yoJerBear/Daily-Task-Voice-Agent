# Daily Task Voice Agent - Development Spec (Execution Ready)

> Built from `yoJerBear/livekit-agent-generator` using `agent_voice.py` as the base.

---

## 1) Product Definition

### Objective
Build a daily standup voice agent that:
1. Runs a guided 5-phase morning conversation.
2. Uses calendar context (mock now, real provider later).
3. Produces a spoken recap plus a saved markdown summary.
4. Is designed for easy provider swaps (Google/Notion/Linear/Jira/Slack) without changing core agent logic.

### v1 Scope (must ship first)
- Voice flow in `agent_standup.py` with 5 phases.
- Provider interface layer with:
  - active: mock calendar, stub tasks, local summary dispatcher
  - stubs: Google calendar, Notion/Linear/Jira task providers, Slack/Notion dispatchers
- Dynamic system prompt assembled from pre-fetched context.
- Local markdown summary output to `./summaries`.

### Out of scope (v1)
- OAuth implementation details for Google/Notion/Linear/Jira.
- Persistent memory across days.
- Production web UI beyond base LiveKit console/web flow.

---

## 2) Success Criteria (Definition of Done)

Project is complete when all are true:
- `python agent_standup.py console` runs without code changes.
- Agent finishes full 5-phase conversation in one session.
- Calendar data is referenced during Phase 3.
- Open time blocks are computed from events and mentioned in Phase 4.
- On confirmation in Phase 5, summary markdown is saved to `SUMMARY_OUTPUT_DIR`.
- Session closes cleanly after recap.
- Switching providers with env flags does not require editing agent flow code.
- Basic tests pass (see Test Plan section).

---

## 3) Architecture

```
User (mic/speaker)
  -> LiveKit Room (WebRTC)
    -> agent_standup.py
       |- STT: Deepgram Nova-3
       |- LLM: OpenAI GPT-4o
       |- TTS: Cartesia
       |- VAD: Silero
       |- providers/
       |   |- CalendarProvider (mock now, Google later)
       |   |- TaskProvider (stub now, Notion/Linear/Jira later)
       |   |- SummaryDispatcher (local now, Slack/Notion later)
       |- prompts/system_prompt.py
       |- summary_writer.py
```

### Core design rule
Agent orchestration must depend only on provider interfaces, never on provider-specific SDK code.

---

## 4) Target File Structure

```
daily-task-voice-agent/
├── agent_standup.py
├── config.py
├── prompts/
│   └── system_prompt.py
├── providers/
│   ├── base.py
│   ├── calendar_mock.py
│   ├── calendar_google.py
│   ├── tasks_stub.py
│   ├── tasks_notion.py
│   ├── tasks_linear.py
│   ├── tasks_jira.py
│   ├── dispatcher_local.py
│   ├── dispatcher_slack.py
│   └── dispatcher_notion.py
├── tools/
│   ├── calendar_tools.py
│   ├── scheduling_tools.py
│   └── summary_tools.py
├── models/
│   └── standup_summary.py
├── summaries/              # generated output (gitignored)
├── tests/
│   ├── test_open_time_blocks.py
│   ├── test_prompt_builder.py
│   └── test_summary_markdown.py
├── requirements.txt
└── .env.local
```

Notes:
- If `models/` already exists in base template, use it; otherwise create it.
- Keep tools pure where possible (`get_open_time_blocks` must be deterministic).

---

## 5) Data Contracts

Use these normalized payloads across providers and tools.

### Calendar event shape
```python
{
    "title": str,
    "start": "HH:MM",   # 24h local time
    "end": "HH:MM",     # 24h local time
    "recurring": bool,
    "notes": str | None
}
```

### Task shape
```python
{
    "title": str,
    "source": str,      # notion | linear | jira | stub
    "priority": str,    # low | medium | high
    "due": str | None   # YYYY-MM-DD
}
```

### StandupSummary shape
```python
{
    "date": str,                # YYYY-MM-DD
    "energy": str,              # high | medium | low | unknown
    "completed": list[str],
    "blockers": list[str],
    "carry_overs": list[str],
    "meetings": list[dict],     # normalized events
    "focus_blocks": list[dict], # {"start","end","duration_minutes","anchor"}
    "top_priorities": list[str],
    "session_seconds": int
}
```

---

## 6) Provider Layer

### Interfaces (`providers/base.py`)
```python
from abc import ABC, abstractmethod

class CalendarProvider(ABC):
    @abstractmethod
    async def get_events(self, date: str) -> list[dict]:
        ...

class TaskProvider(ABC):
    @abstractmethod
    async def get_tasks(self, date: str) -> list[dict]:
        ...

class SummaryDispatcher(ABC):
    @abstractmethod
    async def dispatch(self, summary: dict, markdown: str) -> None:
        ...
```

### Required implementations
- `MockCalendarProvider`: return stable sample day.
- `StubTaskProvider`: return `[]`.
- `LocalSummaryDispatcher`: no network call; writes only local artifacts if needed.

### Required stubs
- `GoogleCalendarProvider`, `NotionTaskProvider`, `LinearTaskProvider`, `JiraTaskProvider`
- `SlackSummaryDispatcher`, `NotionSummaryDispatcher`

Stub behavior:
- Raise `NotImplementedError` with clear message.
- Do not import unavailable SDKs at module import time.

---

## 7) Runtime Configuration (`config.py`)

Provider selection is env-driven.

```python
import os

def get_calendar_provider():
    if os.getenv("CALENDAR_PROVIDER") == "google":
        from providers.calendar_google import GoogleCalendarProvider
        return GoogleCalendarProvider()
    from providers.calendar_mock import MockCalendarProvider
    return MockCalendarProvider()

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
```

---

## 8) Conversation State Machine

Use explicit phase enum and transition guards.

### Phase order (strict)
1. Morning check-in
2. Yesterday recap
3. Calendar and meetings
4. Today's priorities
5. Wrap-up and confirmation

### State fields (minimum)
- `current_phase: int`
- `summary: StandupSummary`
- `events_cache: list[dict]`
- `tasks_cache: list[dict]`
- `open_blocks_cache: list[dict]`
- `session_started_at: datetime`

### Transition rules
- Move forward only when completion signal for current phase is met.
- No skipping backwards unless user explicitly asks to revise plan.
- If user asks unrelated questions, answer briefly then resume current phase.

---

## 9) Prompting Strategy

System prompt is built once at session start after pre-fetch:
- calendar events
- tasks
- date string

Prompt requirements:
- concise tone, one question at a time
- no phase-name announcements out loud
- include calendar context only if present
- target 8-12 minute session

Implement in `prompts/system_prompt.py`:
- `build_system_prompt(events: list, tasks: list, date: str) -> str`
- helper formatters for events/tasks

---

## 10) Tool and Utility Functions

### `get_calendar_events(date: str = "today") -> list[dict]`
- Delegates to active calendar provider.
- Called in Python orchestration flow, not by LLM.

### `get_tasks(date: str = "today") -> list[dict]`
- Delegates to active task provider.

### `get_open_time_blocks(events, workday_start="09:00", workday_end="18:00", min_duration_minutes=30) -> list[dict]`
- Pure deterministic function.
- Sort events, merge overlaps, compute free windows.
- Return list of `{start, end, duration_minutes}`.

### `save_standup_summary(summary: dict) -> str`
- Renders markdown.
- Writes `standup_YYYY-MM-DD.md` in output dir.
- Returns written path.

---

## 11) Session End Behavior

When Phase 5 is confirmed:
1. Finalize summary object.
2. Write markdown via `save_standup_summary`.
3. Dispatch to all active dispatchers (fan-out, best-effort).
4. Speak verbal recap.
5. Graceful disconnect.

Error handling:
- If one dispatcher fails, log warning and continue others.
- If file write fails, tell user summary could not be saved and keep session open for retry.

---

## 12) Environment Variables

```bash
# LiveKit
LIVEKIT_URL=
LIVEKIT_API_KEY=
LIVEKIT_API_SECRET=

# Model providers
OPENAI_API_KEY=
DEEPGRAM_API_KEY=
CARTESIA_API_KEY=
CARTESIA_VOICE_ID=

# Output
SUMMARY_OUTPUT_DIR=./summaries

# Provider switches (optional)
# CALENDAR_PROVIDER=google
# GOOGLE_CALENDAR_CREDENTIALS_PATH=./credentials.json
# GOOGLE_CALENDAR_TOKEN_PATH=./token.json
# GOOGLE_CALENDAR_ID=primary

# TASK_PROVIDER=notion   # notion | linear | jira
# NOTION_API_KEY=
# NOTION_DATABASE_ID=

# LINEAR_API_KEY=
# JIRA_API_TOKEN=
# JIRA_BASE_URL=
# JIRA_EMAIL=

# Dispatchers
# SLACK_WEBHOOK_URL=
# NOTION_SUMMARY_PAGE_ID=
```

---

## 13) Implementation Plan (Ordered)

### Milestone A - Scaffold and config
- Create file structure and provider interfaces.
- Add env-based provider wiring.
- Confirm app boots in console mode.

### Milestone B - Core utilities
- Implement event normalization and open-block calculation.
- Implement summary markdown rendering and file save utility.
- Add local dispatcher.

### Milestone C - Agent flow
- Fork `agent_voice.py` to `agent_standup.py`.
- Add session state model and phase logic.
- Pre-fetch provider data before phase 3 begins (or at connect if cleaner).

### Milestone D - Prompt and recap
- Implement dynamic prompt builder.
- Add final recap generation from summary state.
- Add graceful close and disconnect.

### Milestone E - Test and harden
- Add unit tests listed below.
- Run one full manual session and capture sample summary artifact.
- Verify provider switching via env flags.

---

## 14) Test Plan

Minimum automated tests:
- `test_open_time_blocks.py`
  - no events
  - adjacent meetings
  - overlapping meetings
  - events outside workday bounds
- `test_prompt_builder.py`
  - no events/tasks
  - events only
  - events + tasks
- `test_summary_markdown.py`
  - renders all sections
  - handles empty optional fields

Manual acceptance script:
1. Start console mode.
2. Complete conversation through all 5 phases.
3. Confirm recap.
4. Verify summary file exists and contains meetings, priorities, focus blocks.

---

## 15) Risks and Mitigations

- **Risk:** phase drift due to open-ended dialog.
  - **Mitigation:** strict phase state machine + concise transition prompts.
- **Risk:** provider SDK import failures.
  - **Mitigation:** lazy imports inside factory functions only.
- **Risk:** failed dispatch blocks session close.
  - **Mitigation:** best-effort dispatch with per-dispatcher try/except.
- **Risk:** malformed event times.
  - **Mitigation:** normalize and validate all `HH:MM` values before scheduling logic.

---

## 16) Stretch Goals (post-v1)

- Activate live Google Calendar provider.
- Add Notion and Linear task ingestion.
- Post recap to Slack.
- Persist carry-overs to local JSON and auto-inject next day.
- Friday weekly review mode.
- Phone entrypoint integration (`agent_phone.py`).

---

## 17) Version

`v2.0` - execution-ready specification for building v1 in this repository.
