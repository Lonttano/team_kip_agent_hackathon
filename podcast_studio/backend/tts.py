"""Voice cloning + synthesis using Chatterbox (Resemble AI, MIT)."""
import re
from pathlib import Path

import torch
import torchaudio
from chatterbox.tts import ChatterboxTTS

BASE = Path(__file__).parent
VOICES_DIR = BASE / "voices"
OUTPUT_DIR = BASE / "output"
MUSIC_DIR = BASE / "music"
for d in (VOICES_DIR, OUTPUT_DIR, MUSIC_DIR):
    d.mkdir(exist_ok=True)

_model: ChatterboxTTS | None = None


def _get_model() -> ChatterboxTTS:
    global _model
    if _model is None:
        device = "cuda" if torch.cuda.is_available() else "cpu"
        _model = ChatterboxTTS.from_pretrained(device=device)
    return _model


def list_voices() -> list[str]:
    return sorted(p.stem for p in VOICES_DIR.glob("*.wav"))


def save_voice_sample(name: str, audio_bytes: bytes) -> str:
    safe = re.sub(r"[^a-zA-Z0-9_-]", "_", name)
    (VOICES_DIR / f"{safe}.wav").write_bytes(audio_bytes)
    return safe


# ---------- Script parsing ----------

SPEAKER_RE = re.compile(r"^\s*\[SPEAKER:\s*([a-zA-Z0-9_-]+)\s*\]\s*$", re.MULTILINE)
DIRECTIVE_RE = re.compile(
    r"\[(?:PAUSE|EMPHASIS|INTRO SEGMENT|OUTRO SEGMENT|TRANSITION|SEGMENT[^\]]*)\]"
)


def _clean_line(text: str) -> str:
    text = DIRECTIVE_RE.sub(" ", text)
    text = re.sub(r"\*([^*]+)\*", r"\1", text)
    return re.sub(r"\s+", " ", text).strip()


def parse_dialogue(script: str, default_voice: str) -> list[tuple[str, str]]:
    """Return [(voice_name, text), ...]. Splits on [SPEAKER: name] markers."""
    parts: list[tuple[str, str]] = []
    matches = list(SPEAKER_RE.finditer(script))

    if not matches:
        cleaned = _clean_line(script)
        return [(default_voice, cleaned)] if cleaned else []

    # Text before first speaker tag → default voice
    pre = _clean_line(script[: matches[0].start()])
    if pre:
        parts.append((default_voice, pre))

    for i, m in enumerate(matches):
        voice = m.group(1)
        end = matches[i + 1].start() if i + 1 < len(matches) else len(script)
        chunk = _clean_line(script[m.end() : end])
        if chunk:
            parts.append((voice, chunk))
    return parts


# ---------- Synthesis ----------

MAX_CHARS = 250


def _split_for_model(text: str) -> list[str]:
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    chunks: list[str] = []
    buf = ""
    for s in sentences:
        if not s:
            continue
        if len(s) > MAX_CHARS:
            if buf:
                chunks.append(buf)
                buf = ""
            for i in range(0, len(s), MAX_CHARS):
                chunks.append(s[i : i + MAX_CHARS])
            continue
        if len(buf) + len(s) + 1 <= MAX_CHARS:
            buf = f"{buf} {s}".strip()
        else:
            if buf:
                chunks.append(buf)
            buf = s
    if buf:
        chunks.append(buf)
    return chunks


def _synth_chunk(text: str, voice_name: str) -> torch.Tensor:
    model = _get_model()
    voice_path = VOICES_DIR / f"{voice_name}.wav"
    if not voice_path.exists():
        raise FileNotFoundError(f"Voice '{voice_name}' not found")
    pieces = []
    for sub in _split_for_model(text):
        pieces.append(model.generate(sub, audio_prompt_path=str(voice_path)))
    return torch.cat(pieces, dim=1)


def _silence(seconds: float, sr: int) -> torch.Tensor:
    return torch.zeros(1, int(seconds * sr))


def synthesize_dialogue(
    script: str,
    default_voice: str,
    pause_between: float = 0.4,
) -> Path:
    segments = parse_dialogue(script, default_voice)
    if not segments:
        raise ValueError("Script is empty after parsing")

    model = _get_model()
    sr = model.sr
    pieces: list[torch.Tensor] = []
    for i, (voice, text) in enumerate(segments):
        if i > 0:
            pieces.append(_silence(pause_between, sr))
        pieces.append(_synth_chunk(text, voice))

    full = torch.cat(pieces, dim=1)
    out_path = OUTPUT_DIR / f"podcast_{abs(hash(script))}.wav"
    torchaudio.save(str(out_path), full, sr)
    return out_path
