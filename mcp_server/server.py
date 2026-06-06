"""MCP server exposing Supertonic on-device TTS."""

from __future__ import annotations

import base64
import json
import os
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from mcp.server.fastmcp import FastMCP
from supertonic import TTS
from supertonic.config import AVAILABLE_LANGUAGES, SUPPORTED_LANGUAGES

MALE_VOICES = {"M1", "M2", "M3", "M4", "M5"}
FEMALE_VOICES = {"F1", "F2", "F3", "F4", "F5"}

DEFAULT_OUTPUT_DIR = Path(
    os.environ.get("SUPERTONIC_MCP_OUTPUT_DIR", Path(__file__).resolve().parent.parent / "outputs" / "mcp")
)

mcp = FastMCP(
    "Supertonic TTS",
    instructions=(
        "On-device text-to-speech using Supertonic 3. "
        "Use synthesize_speech to generate 44.1kHz WAV files locally. "
        "Male voices: M1–M5. Female voices: F1–F5. Default male voice is M1."
    ),
    log_level="CRITICAL",
)

_tts: Optional[TTS] = None


def _get_tts() -> TTS:
    global _tts
    if _tts is None:
        _tts = TTS(auto_download=True)
    return _tts


def _sanitize_filename(text: str, max_len: int = 40) -> str:
    slug = re.sub(r"[^\w\s-]", "", text, flags=re.UNICODE)
    slug = re.sub(r"[-\s]+", "_", slug).strip("_")
    return (slug[:max_len] or "speech").lower()


def _resolve_output_path(text: str, output_path: Optional[str]) -> Path:
    if output_path:
        path = Path(output_path).expanduser().resolve()
        path.parent.mkdir(parents=True, exist_ok=True)
        return path

    DEFAULT_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    return DEFAULT_OUTPUT_DIR / f"{stamp}_{_sanitize_filename(text)}_{uuid.uuid4().hex[:6]}.wav"


@mcp.tool()
def list_voices() -> str:
    """List available Supertonic preset voices (M1–M5 male, F1–F5 female)."""
    tts = _get_tts()
    voices = []
    for name in sorted(tts.voice_style_names):
        if name in MALE_VOICES:
            gender = "male"
        elif name in FEMALE_VOICES:
            gender = "female"
        else:
            gender = "unknown"
        voices.append({"name": name, "gender": gender})
    return json.dumps({"voices": voices, "default_male": "M1", "default_female": "F1"}, indent=2)


@mcp.tool()
def list_languages() -> str:
    """List language codes supported by Supertonic 3 (use 'na' when language is unknown)."""
    return json.dumps(
        {
            "languages": SUPPORTED_LANGUAGES,
            "language_agnostic": "na",
            "all_codes": AVAILABLE_LANGUAGES,
            "default": "en",
        },
        indent=2,
    )


@mcp.tool()
def synthesize_speech(
    text: str,
    voice: str = "M1",
    lang: str = "en",
    speed: float = 1.05,
    total_steps: int = 8,
    output_path: Optional[str] = None,
    include_base64: bool = False,
) -> str:
    """Synthesize speech from text and save a 44.1kHz WAV file.

    Use for any request to speak, read aloud, or generate TTS audio.
    Returns the saved file path, duration, and optional base64 audio data.

    Args:
        text: Text to speak.
        voice: Preset voice name (M1–M5 male, F1–F5 female). Default M1.
        lang: ISO language code (e.g. en, ko, fr) or 'na' for unknown language.
        speed: Speech speed multiplier (0.7–2.0). Default 1.05.
        total_steps: Quality steps 5–12 recommended (default 8). Higher = better, slower.
        output_path: Optional absolute/relative path for the WAV file.
        include_base64: If true, include base64-encoded WAV in the response.
    """
    if not text or not text.strip():
        raise ValueError("text cannot be empty")

    tts = _get_tts()
    if voice not in tts.voice_style_names:
        raise ValueError(
            f"Unknown voice '{voice}'. Available: {', '.join(sorted(tts.voice_style_names))}"
        )

    style = tts.get_voice_style(voice)
    wav, duration = tts.synthesize(
        text=text.strip(),
        voice_style=style,
        lang=lang,
        speed=speed,
        total_steps=total_steps,
    )

    out_path = _resolve_output_path(text, output_path)
    tts.save_audio(wav, str(out_path))

    result: dict[str, object] = {
        "success": True,
        "text": text.strip(),
        "voice": voice,
        "lang": lang,
        "duration_seconds": round(float(duration[0]), 2),
        "sample_rate_hz": tts.sample_rate,
        "output_path": str(out_path),
    }

    if include_base64:
        result["audio_base64"] = base64.b64encode(out_path.read_bytes()).decode("ascii")
        result["mime_type"] = "audio/wav"

    return json.dumps(result, indent=2)
