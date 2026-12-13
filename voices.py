"""Voice reference resolution for Qwen3-TTS voice cloning.

Preset voices are reference samples hosted on the huchukato/garage HF repo at
voices/chatterbox/<name>.wav with an optional <name>.txt transcript beside it —
adding a voice means dropping files there, no code changes. `clone_url`
overrides presets. Qwen3-TTS accepts audio URLs directly, so nothing is
downloaded here except the transcript sidecar.
"""

import re
import urllib.request

VOICES_BASE = "https://huggingface.co/huchukato/garage/resolve/main/voices/chatterbox"


def _fetch_text(url: str) -> str | None:
    try:
        with urllib.request.urlopen(url, timeout=15) as r:
            return r.read().decode("utf-8").strip() or None
    except Exception:
        return None


def voice_name(voice: str | None, default: str = "narratore") -> str:
    """'[IT · Narratore] - narratore' -> 'narratore'."""
    raw = re.sub(r"^\[[^\]]*\]\s*-\s*", "", (voice or default).strip())
    return re.sub(r"[^\w-]+", "_", raw.lower()).strip("_")


def resolve_voice(voice: str | None, clone_url: str | None) -> tuple[str, str | None]:
    """Return (ref_audio_url_or_path, ref_text). ref_text may be None
    (-> x_vector_only_mode clone)."""
    if clone_url:
        return clone_url, None
    base = f"{VOICES_BASE}/{voice_name(voice)}"
    return f"{base}.wav", _fetch_text(f"{base}.txt")
