"""LiveKit voice worker: daily standup with editable YAML schedule."""

from __future__ import annotations

import logging
import os
from datetime import date, datetime
from pathlib import Path

from dotenv import load_dotenv

_root = Path(__file__).resolve().parent
load_dotenv(_root / ".env.local")
load_dotenv(_root / ".env")

from livekit.agents import (
    Agent,
    AgentServer,
    AgentSession,
    JobContext,
    JobProcess,
    MetricsCollectedEvent,
    RunContext,
    TurnHandlingOptions,
    cli,
    inference,
    metrics,
    room_io,
    text_transforms,
)
from livekit.agents.beta import EndCallTool
from livekit.agents.llm import function_tool
from livekit.plugins import silero
from livekit.plugins.turn_detector.multilingual import MultilingualModel

from prompts.system_prompt import build_system_prompt
from tools.calendar_tools import get_calendar_events, get_tasks
from tools.scheduling_tools import get_open_time_blocks
from tools.summary_tools import save_standup_summary

logger = logging.getLogger("standup-voice")

_VOICE_APPENDIX = """

Tool usage (required for phase 5):
- When the user clearly confirms the recap (yes, sounds good, correct, let's save it), call save_standup_summary with the lists you gathered during the call. Each list item should capture the most specific phrasing they offered — if they stayed vague, the strings will reflect that; you may have warned them earlier that summary quality follows detail.
- Immediately after a successful save, use the end-call tool to disconnect. Say a brief closing line first if you have not already.

Voice style:
- This is their personal daily assessment — not a corporate standup. Stay grounded and curious.
- If they give vague answers, ask one gentle follow-up before moving on; the saved summary is only as good as what they share.
- Do not read markdown, bullets, or special characters aloud.
- Keep each turn to one or two short sentences except the final recap or when you need one clarifying follow-up.
"""


class StandupVoiceAgent(Agent):
    def __init__(
        self,
        *,
        instructions: str,
        meetings: list[dict],
        open_blocks: list[dict],
        summary_date: str,
        started_at: datetime,
    ) -> None:
        self._meetings = meetings
        self._open_blocks = list(open_blocks)
        self._summary_date = summary_date
        self._started_at = started_at
        self._saved = False
        super().__init__(instructions=instructions + _VOICE_APPENDIX, tools=[EndCallTool()])

    async def on_enter(self) -> None:
        self.session.generate_reply(
            instructions=(
                "Start their personal daily check-in: one warm greeting, then ask how they're "
                "showing up today (energy or headspace) in a single short question. "
                "Do not list meetings yet."
            )
        )

    @function_tool
    async def save_standup_summary(
        self,
        context: RunContext,
        energy: str,
        completed: list[str],
        blockers: list[str],
        carry_overs: list[str],
        top_priorities: list[str],
    ) -> str:
        """Save the standup to a markdown file under ./summaries. Call only after user confirms the recap."""

        _ = context
        if self._saved:
            return "Summary was already saved for this session."

        e = (energy or "").strip().lower()
        if e not in {"high", "medium", "low"}:
            e = "unknown"

        blocks = [dict(b) for b in self._open_blocks]
        if top_priorities and blocks:
            blocks[0]["anchor"] = top_priorities[0]

        from models.standup_summary import StandupSummary

        summary = StandupSummary(
            date=self._summary_date,
            energy=e,
            completed=[str(x).strip() for x in completed if str(x).strip()],
            blockers=[str(x).strip() for x in blockers if str(x).strip()],
            carry_overs=[str(x).strip() for x in carry_overs if str(x).strip()],
            meetings=list(self._meetings),
            focus_blocks=blocks,
            top_priorities=[str(x).strip() for x in top_priorities if str(x).strip()],
            session_seconds=int((datetime.now() - self._started_at).total_seconds()),
        )

        path = await save_standup_summary(summary.as_dict())
        self._saved = True
        logger.info("Standup summary saved to %s", path)
        return f"Saved standup summary to {path}. Now end the call with the end-call tool after a short goodbye."


server = AgentServer()


def prewarm(proc: JobProcess) -> None:
    proc.userdata["vad"] = silero.VAD.load()


server.setup_fnc = prewarm


@server.rtc_session()
async def entrypoint(ctx: JobContext) -> None:
    ctx.log_context_fields = {"room": ctx.room.name}

    started_at = datetime.now()
    summary_date = date.today().isoformat()

    events = await get_calendar_events("today")
    tasks = await get_tasks("today")
    open_blocks = get_open_time_blocks(events)

    base_prompt = build_system_prompt(events=events, tasks=tasks, date=summary_date)
    logger.info("Loaded %d meetings, %d focus gaps", len(events), len(open_blocks))

    voice_id = os.getenv("CARTESIA_VOICE_ID") or "9626c31c-bec5-4cca-baa8-f8ba9e84c8bc"
    llm_model = os.getenv("LIVEKIT_LLM_MODEL", "openai/gpt-4o-mini")

    session: AgentSession = AgentSession(
        stt=inference.STT("deepgram/nova-3", language="en"),
        llm=inference.LLM(llm_model),
        tts=inference.TTS("cartesia/sonic-3", voice=voice_id),
        vad=ctx.proc.userdata["vad"],
        turn_handling=TurnHandlingOptions(
            turn_detection=MultilingualModel(),
            interruption={
                "resume_false_interruption": True,
                "false_interruption_timeout": 1.0,
            },
        ),
        preemptive_generation=True,
        aec_warmup_duration=3.0,
        tts_text_transforms=[
            "filter_emoji",
            "filter_markdown",
            text_transforms.replace({"LiveKit": "<<ˈ|l|aɪ|v>> <<ˈ|k|ɪ|t>>"}),
        ],
    )

    @session.on("metrics_collected")
    def _on_metrics_collected(ev: MetricsCollectedEvent) -> None:
        metrics.log_metrics(ev.metrics)

    async def log_usage() -> None:
        logger.info("Usage: %s", session.usage)

    ctx.add_shutdown_callback(log_usage)

    await session.start(
        agent=StandupVoiceAgent(
            instructions=base_prompt,
            meetings=events,
            open_blocks=open_blocks,
            summary_date=summary_date,
            started_at=started_at,
        ),
        room=ctx.room,
        room_options=room_io.RoomOptions(
            audio_input=room_io.AudioInputOptions(),
        ),
    )


if __name__ == "__main__":
    cli.run_app(server)
