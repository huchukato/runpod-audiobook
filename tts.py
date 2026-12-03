"""Long-form TTS pipeline: sentence chunking -> Chatterbox synthesis -> concat -> mp3.

One job = one segment (1-3 minutes of audio). The caller (ForgeHub books panel)
splits the book into segments; this module only cares about prosody-quality
chunking inside a segment and consistent voice across chunks.
"""

import base64
import os
import re
import subprocess
import tempfile

import torch

from voices import resolve_voice

MODEL = None
_MODEL_LANG = None

# Sentence splitter: keep common abbreviations intact (numbers, initials, etc.)
_SENTENCE_RE = re.compile(r"(?<=[.!?…])\s+(?=[A-ZÀ-Ý0-9«\"'])")
_MAX_CHUNK_CHARS = 1200
_CHUNK_SILENCE_S = 0.08


def get_model():
    global MODEL
    if MODEL is None:
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS

        MODEL = ChatterboxMultilingualTTS.from_pretrained(device="cuda", t3_model="v3")
    return MODEL


def chunk_text(text: str, max_chars: int = _MAX_CHUNK_CHARS) -> list[str]:
    """Split into sentence-boundary chunks under max_chars (prosody quality)."""
    sentences = _SENTENCE_RE.split(text.strip())
    chunks: list[str] = []
    cur = ""
    for s in sentences:
        s = s.strip()
        if not s:
            continue
        if len(cur) + len(s) + 1 <= max_chars or not cur:
            cur = f"{cur} {s}".strip()
        else:
            chunks.append(cur)
            cur = s
        # A single overlong sentence (no punctuation) gets hard-split.
        while len(cur) > max_chars * 1.5:
            cut = cur.rfind(" ", 0, max_chars)
            cut = cut if cut > max_chars // 2 else max_chars
            chunks.append(cur[:cut].strip())
            cur = cur[cut:].strip()
    if cur:
        chunks.append(cur)
    return chunks


def _concat_wavs(wavs: list[torch.Tensor], sr: int) -> torch.Tensor:
    silence = torch.zeros(int(sr * _CHUNK_SILENCE_S), dtype=wavs[0].dtype)
    out: list[torch.Tensor] = []
    for i, w in enumerate(wavs):
        if i:
            out.append(silence)
        out.append(w.cpu())
    return torch.cat(out)


def _ffmpeg(args: list[str]) -> None:
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", *args], check=True)


def synthesize(
    text: str,
    voice: str | None = None,
    clone_url: str | None = None,
    language: str = "it",
    speed: float = 1.0,
    exaggeration: float = 0.5,
    cfg_weight: float = 0.5,
    temperature: float = 0.8,
) -> dict:
    """Generate one segment. Returns {"audio_b64", "duration_s", "chunks"}."""
    model = get_model()
    sr = model.sr
    chunks = chunk_text(text)
    if not chunks:
        raise ValueError("empty text")

    with tempfile.TemporaryDirectory() as tmp:
        prompt_path = resolve_voice(voice, clone_url, tmp)

        wavs = []
        for chunk in chunks:
            kwargs = {"language_id": language}
            if prompt_path:
                kwargs["audio_prompt_path"] = prompt_path
            wav = model.generate(
                chunk,
                exaggeration=exaggeration,
                cfg_weight=cfg_weight,
                temperature=temperature,
                **kwargs,
            )
            wavs.append(wav.squeeze().cpu())

        full = _concat_wavs(wavs, sr)
        raw_wav = os.path.join(tmp, "raw.wav")
        import torchaudio as ta

        ta.save(raw_wav, full.unsqueeze(0), sr)

        out_mp3 = os.path.join(tmp, "out.mp3")
        filters = ["loudnorm=I=-19:TP=-1.5"]
        speed = min(max(float(speed or 1.0), 0.5), 2.0)
        if abs(speed - 1.0) > 0.01:
            filters.append(f"atempo={speed}")
        _ffmpeg(["-y", "-i", raw_wav, "-af", ",".join(filters),
                 "-codec:a", "libmp3lame", "-b:a", "64k", "-ac", "1", out_mp3])

        with open(out_mp3, "rb") as f:
            audio_b64 = base64.b64encode(f.read()).decode()
        duration_s = round(full.shape[-1] / sr, 2)

    return {"audio_b64": audio_b64, "duration_s": duration_s, "chunks": len(chunks)}
