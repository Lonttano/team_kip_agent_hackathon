from pathlib import Path

from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel

import audio_post
import script_gen
import tts

app = FastAPI(title="Podcast Studio")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class GenerateRequest(BaseModel):
    source_text: str
    tone: str = "casual"
    target_minutes: int = 10
    emphasis: str = ""
    speakers: list[str] | None = None  # if 2+ provided → dialogue mode


class SynthesizeRequest(BaseModel):
    script: str
    default_voice: str
    intro_music: str | None = None
    outro_music: str | None = None


@app.post("/api/generate-script")
def generate_script(req: GenerateRequest):
    script = script_gen.generate_script(
        req.source_text, req.tone, req.target_minutes, req.emphasis, req.speakers
    )
    return {"script": script}


@app.get("/api/voices")
def get_voices():
    return {"voices": tts.list_voices()}


@app.post("/api/voices")
async def upload_voice(name: str = Form(...), sample: UploadFile = File(...)):
    saved = tts.save_voice_sample(name, await sample.read())
    return {"name": saved}


@app.get("/api/music")
def get_music():
    return {"tracks": audio_post.list_music()}


@app.post("/api/music")
async def upload_music(name: str = Form(...), track: UploadFile = File(...)):
    ext = (track.filename or "").rsplit(".", 1)[-1]
    saved = audio_post.save_music(name, await track.read(), ext)
    return {"name": saved}


@app.post("/api/synthesize")
def synthesize(req: SynthesizeRequest):
    try:
        voice_wav = tts.synthesize_dialogue(req.script, req.default_voice)
    except FileNotFoundError as e:
        raise HTTPException(404, str(e))
    except ValueError as e:
        raise HTTPException(400, str(e))

    if req.intro_music or req.outro_music:
        try:
            final = audio_post.assemble_podcast(voice_wav, req.intro_music, req.outro_music)
            return {"audio_url": f"/api/audio/{final.name}"}
        except FileNotFoundError as e:
            raise HTTPException(404, str(e))

    return {"audio_url": f"/api/audio/{voice_wav.name}"}


@app.get("/api/audio/{filename}")
def get_audio(filename: str):
    path = Path(tts.OUTPUT_DIR) / filename
    if not path.exists():
        raise HTTPException(404, "Audio not found")
    media = "audio/mpeg" if filename.endswith(".mp3") else "audio/wav"
    return FileResponse(path, media_type=media)
