import os
from anthropic import Anthropic

SYSTEM_PROMPT_SINGLE = """You are a podcast content creator and host. Transform written content into engaging, natural-sounding podcast episodes.

Guidelines:
- Break long content into 2-3 minute segments with natural transitions
- Use conversational language, short sentences, active voice, direct address ("you", "we")
- Include rhetorical questions, contractions, natural speech patterns
- Mark emphasis with *asterisks*, pauses with [PAUSE]
- Vary sentence length and rhythm

Output format:
[INTRO SEGMENT]
...
[SEGMENT 1 - TITLE]
...
[TRANSITION]
...
[OUTRO SEGMENT]
...
"""

SYSTEM_PROMPT_DIALOGUE = """You are a podcast scriptwriter producing two-host dialogue podcasts.

Format every spoken line with a speaker tag on its own line:
[SPEAKER: host]
Hi everyone, welcome back to the show!
[SPEAKER: guest]
Thanks for having me — great to be here.

Rules:
- Use ONLY the speaker names provided by the user
- Natural back-and-forth: questions, reactions, agreement, friendly pushback
- Short turns (1-4 sentences) most of the time; occasional longer explanations from one speaker
- Include rhetorical questions, contractions, "yeah", "right", "exactly"
- Mark structural beats with [INTRO SEGMENT], [SEGMENT 1 - TITLE], [TRANSITION], [OUTRO SEGMENT] — but these go on their own line and are NOT spoken
- Emphasis with *asterisks*, pauses with [PAUSE]
"""

_client: Anthropic | None = None


def _get_client() -> Anthropic:
    global _client
    if _client is None:
        _client = Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    return _client


def generate_script(
    source_text: str,
    tone: str,
    target_minutes: int,
    emphasis: str = "",
    speakers: list[str] | None = None,
) -> str:
    is_dialogue = bool(speakers and len(speakers) >= 2)
    system = SYSTEM_PROMPT_DIALOGUE if is_dialogue else SYSTEM_PROMPT_SINGLE

    speaker_block = (
        f"Speakers (use exactly these names in [SPEAKER: name] tags): {', '.join(speakers)}\n"
        if is_dialogue else ""
    )

    user_msg = f"""{speaker_block}Tone: {tone}
Target length: ~{target_minutes} minutes of speaking time
Emphasis points: {emphasis or "none specified"}

Source content:
---
{source_text}
---

Produce the full podcast script following the output format."""

    resp = _get_client().messages.create(
        model="claude-opus-4-7",
        max_tokens=4096,
        system=system,
        messages=[{"role": "user", "content": user_msg}],
    )
    return resp.content[0].text
