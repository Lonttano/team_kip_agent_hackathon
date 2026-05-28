# Backend

## Setup

Requires Python 3.10 or 3.11 (Coqui TTS does not support 3.12+ yet).

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env  # fill in ANTHROPIC_API_KEY
```

## Run

```powershell
uvicorn main:app --reload --port 8000
```

First call to `/api/synthesize` will download the XTTS-v2 model (~2GB). You'll be prompted to accept the Coqui non-commercial license on first load.

## Endpoints

- `POST /api/generate-script` — text → podcast script
- `GET  /api/voices` — list trained voices
- `POST /api/voices` — upload a voice sample (6+ seconds of clean speech)
- `POST /api/synthesize` — script + voice → audio
- `GET  /api/audio/{filename}` — fetch generated audio
