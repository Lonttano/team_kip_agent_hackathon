"""Audio post-processing: intro/outro music, fades, normalization. Requires ffmpeg."""
import os
import re
import shutil
from pathlib import Path

from pydub import AudioSegment
from pydub.effects import normalize


def _find_ffmpeg() -> str | None:
    if shutil.which("ffmpeg"):
        return shutil.which("ffmpeg")
    # Common winget install location
    winget = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WinGet" / "Packages"
    if winget.exists():
        hits = list(winget.glob("Gyan.FFmpeg*/**/bin/ffmpeg.exe"))
        if hits:
            return str(hits[0])
    return None


_ffmpeg = _find_ffmpeg()
if _ffmpeg:
    AudioSegment.converter = _ffmpeg
    AudioSegment.ffmpeg = _ffmpeg
    AudioSegment.ffprobe = str(Path(_ffmpeg).with_name("ffprobe.exe"))

BASE = Path(__file__).parent
MUSIC_DIR = BASE / "music"
OUTPUT_DIR = BASE / "output"


def list_music() -> list[str]:
    return sorted(p.stem for p in MUSIC_DIR.glob("*") if p.suffix.lower() in {".mp3", ".wav", ".m4a", ".ogg"})


def save_music(name: str, audio_bytes: bytes, ext: str) -> str:
    safe = re.sub(r"[^a-zA-Z0-9_-]", "_", name)
    ext = ext.lower().lstrip(".")
    if ext not in {"mp3", "wav", "m4a", "ogg"}:
        raise ValueError(f"Unsupported audio format: {ext}")
    (MUSIC_DIR / f"{safe}.{ext}").write_bytes(audio_bytes)
    return safe


def _load_music(name: str) -> AudioSegment:
    for ext in ("wav", "mp3", "m4a", "ogg"):
        p = MUSIC_DIR / f"{name}.{ext}"
        if p.exists():
            return AudioSegment.from_file(p)
    raise FileNotFoundError(f"Music '{name}' not found")


def assemble_podcast(
    voice_wav: Path,
    intro: str | None = None,
    outro: str | None = None,
    intro_duration_ms: int = 6000,
    outro_duration_ms: int = 6000,
    crossfade_ms: int = 1500,
    music_gain_db: float = -6.0,
    bed_under_voice_db: float = -22.0,
) -> Path:
    """Build final podcast: [intro music] → [crossfade into voice with bed] → [outro music].

    `voice_wav` is the raw synthesized speech. Intro/outro are music track names.
    """
    voice = normalize(AudioSegment.from_file(voice_wav))
    track = voice

    if intro:
        intro_full = _load_music(intro) + music_gain_db
        intro_lead = intro_full[: intro_duration_ms].fade_in(500).fade_out(crossfade_ms)
        track = intro_lead.append(track, crossfade=crossfade_ms)

        # Optional music bed under first few seconds of voice
        bed_len = min(8000, len(voice))
        bed = (intro_full[intro_duration_ms : intro_duration_ms + bed_len] + bed_under_voice_db).fade_out(2000)
        if len(bed) > 0:
            head = track[: len(intro_lead) - crossfade_ms + bed_len]
            tail = track[len(intro_lead) - crossfade_ms + bed_len :]
            head = head.overlay(bed, position=len(intro_lead) - crossfade_ms)
            track = head + tail

    if outro:
        outro_full = _load_music(outro) + music_gain_db
        outro_tail = outro_full[: outro_duration_ms].fade_in(crossfade_ms).fade_out(2000)
        track = track.append(outro_tail, crossfade=crossfade_ms)

    out_path = OUTPUT_DIR / f"final_{voice_wav.stem}.mp3"
    track.export(out_path, format="mp3", bitrate="192k")
    return out_path
