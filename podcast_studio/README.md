# Podcast Studio

Turn any text into a podcast — single-host or multi-speaker dialogue — spoken in your own cloned voice, with optional intro/outro music.

- **Frontend:** React + Vite + TypeScript
- **Backend:** FastAPI (Python 3.11)
- **Script generation:** Claude (Anthropic API)
- **Voice cloning:** [Chatterbox](https://github.com/resemble-ai/chatterbox) (Resemble AI, MIT)
- **Audio post:** pydub + ffmpeg (intro/outro music, fades, normalization)

## Recommended: Docker

This avoids Python version headaches (Chatterbox needs 3.10/3.11; your system Python is 3.13).

```powershell
copy .env.example .env   # add your ANTHROPIC_API_KEY
docker compose up --build
```

Open http://localhost:5173. First synthesis call downloads the Chatterbox model (~1 GB) into a cached Docker volume.

For GPU acceleration, uncomment the `deploy.resources.devices` block in [docker-compose.yml](docker-compose.yml) and install the NVIDIA Container Toolkit.

## Local dev (without Docker)

Requires Python **3.10 or 3.11** (Chatterbox does not support 3.13). You'll also need **ffmpeg** on PATH.

```powershell
# Backend
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env   # add ANTHROPIC_API_KEY
uvicorn main:app --reload --port 8000

# Frontend (separate terminal)
cd frontend
npm install
npm run dev
```

## Workflow

1. **Script** — paste text, pick tone + length. Toggle *multi-speaker* to get a dialogue with named speakers (`[SPEAKER: host]` tags in the script).
2. **Voices** — upload clean WAV samples (6+ seconds, ideally 30-60s of varied speech). Name them to match the speaker tags in your script.
3. **Music** — upload intro/outro tracks (MP3/WAV/M4A/OGG).
4. **Synthesize** — the Synthesize page auto-detects speaker tags in the script and warns about missing voices. Pick optional intro/outro music. Get a downloadable MP3.

## Multi-speaker format

The script generator emits dialogue like:

```
[SPEAKER: host]
Welcome back, everyone. Today we're digging into…
[SPEAKER: guest]
Yeah, and what's wild about this is…
```

For each `[SPEAKER: name]` block, a voice file `voices/name.wav` is used. Lines outside any speaker block use the *default voice* selected on the Synthesize page.

## Caveats

- **CPU is slow** — minutes per podcast. GPU strongly recommended.
- **No content moderation** — don't clone anyone's voice without consent.
- **Storage isn't cleaned** — `backend/voices/`, `backend/music/`, `backend/output/` grow forever. Add a cleanup cron in production.
