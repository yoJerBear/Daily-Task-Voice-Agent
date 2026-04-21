# Daily Task Voice Agent

Implementation scaffold for a daily standup assistant with provider interfaces, console flow, and markdown summary output.

## One command (voice + open summary when done)

From this folder, double-click or run:

- **`run_standup.bat`** — starts **`agent_standup_voice.py console`** (local voice session). When the process exits, it opens today’s `summaries\standup_YYYY-MM-DD.md` (or the newest `standup_*.md` if today’s file is missing).

PowerShell directly:

- `.\run_standup.ps1` — same as the `.bat`
- `.\run_standup.ps1 -Text` — text standup only (no voice)
- `.\run_standup.ps1 -NoOpen` — run without opening the markdown afterward

**Elgato Stream Deck:** add an action that opens or runs:

- **Open:** `run_standup.bat` (use the full path under `Daily Task Voice Agent`), or  
- **System, Open:** `cmd.exe` with arguments: `/c "C:\Users\YOU\Desktop\Daily Task Voice Agent\run_standup.bat"` (adjust the path).

First time with voice, run once: `python agent_standup_voice.py download-files`

## Run (manual)

1. Create and activate a virtual environment.
2. Install dependencies:
   - `pip install -r requirements.txt`
3. Copy `.env.local.example` to `.env.local` and set variables. The app loads `.env.local` (then `.env`) on startup.
4. Edit **`user_schedule.yaml`** with your meetings (used by default; no Google Calendar required).
5. Start console mode:
   - `python agent_standup.py console`

## Voice (LiveKit)

From the project folder (same `.env.local` as your other LiveKit worker):

- First time only (downloads turn-detector assets): `python agent_standup_voice.py download-files`
- `python agent_standup_voice.py dev` — connect from the [LiveKit Agents](https://docs.livekit.io/agents/) dev flow or your usual client.
- `python agent_standup_voice.py console` — quick local audio test without a separate front end.

Optional: set `LIVEKIT_LLM_MODEL` (default `openai/gpt-4o-mini`) and `CARTESIA_VOICE_ID` in `.env.local`.

## Test

- `python -m unittest discover -s tests -v`

## Current Status

- Working now:
  - 5-phase console standup flow.
  - Editable YAML schedule (`user_schedule.yaml`) as default calendar.
  - LiveKit voice worker (`agent_standup_voice.py`).
  - Mock calendar if `CALENDAR_PROVIDER=mock`.
  - Stub task provider.
  - Open focus block calculation.
  - Summary markdown generation and local save.
- Not implemented yet (intentionally stubbed):
  - Google Calendar provider.
  - Notion/Linear/Jira task providers.
  - Slack/Notion summary dispatch.
