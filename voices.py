"""Voice reference resolution.

Preset voices are reference samples hosted on the huchukato/garage HF repo at
voices/chatterbox/<name>.wav — adding a voice means dropping a file there
(the folder syncs to HF), no code changes. `clone_url` overrides presets.
"""

import os
import re
import tempfile
import urllib.request

VOICES_BASE = "https://huggingface.co/huchukato/garage/resolve/main/voices/chatterbox"


def _download(url: str, dest_dir: str) -> str:
    ext = os.path.splitext(urllib.parse.urlparse(url).path)[1] or ".wav"
    path = os.path.join(dest_dir, f"ref{ext}")
    urllib.request.urlretrieve(url, path)
    return path


def resolve_voice(voice: str | None, clone_url: str | None, tmp_dir: str) -> str | None:
    """Return a local reference-sample path, or None for the model default voice."""
    if clone_url:
        return _download(clone_url, tmp_dir)
    if voice:
        name = re.sub(r"[^\w-]+", "_", voice.strip().lower()).strip("_")
        return _download(f"{VOICES_BASE}/{name}.wav", tmp_dir)
    return None
