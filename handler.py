"""RunPod serverless handler — audiobook segment TTS (Chatterbox Multilingual V3).

Job input:
  {
    "text":          "...",            # one segment (1-3 min of audio), required
    "voice":         "narratrice-calda",  # optional preset name (voices/chatterbox/<name>.wav on HF)
    "clone_url":     "https://...",    # optional reference sample, overrides voice
    "language":      "it",             # Chatterbox language id
    "speed":         1.0,              # 0.5-2.0 playback speed
    "exaggeration":  0.5,              # Chatterbox emotion control
    "cfg_weight":    0.5,
    "temperature":   0.8
  }

Output: {"audio_b64": "...", "duration_s": 123.4, "chunks": 3}
"""

import runpod

from tts import synthesize

MAX_TEXT_CHARS = 8000


def handler(job):
    job_input = job.get("input") or {}
    text = str(job_input.get("text") or "").strip()
    if not text:
        return {"error": "empty text"}
    if len(text) > MAX_TEXT_CHARS:
        return {"error": f"text too long ({len(text)} chars, max {MAX_TEXT_CHARS}) — split into segments"}

    try:
        return synthesize(
            text,
            voice=job_input.get("voice"),
            clone_url=job_input.get("clone_url"),
            language=job_input.get("language") or "it",
            speed=job_input.get("speed") or 1.0,
            exaggeration=job_input.get("exaggeration") or 0.5,
            cfg_weight=job_input.get("cfg_weight") or 0.5,
            temperature=job_input.get("temperature") or 0.8,
        )
    except Exception as exc:  # surface a clean error to the client
        return {"error": f"{type(exc).__name__}: {exc}"}


runpod.serverless.start({"handler": handler})
