# runpod-audiobook

Serverless TTS worker for audiobook reading — one job = one segment (1-3 min of audio).
Model: **Chatterbox Multilingual V3** (0.5B, 23 languages, MIT) baked into the image —
no ComfyUI, no network volume, cold start ~15-30s.

Part of the ForgeHub audiobook reader: the app splits an EPUB/PDF into segments and
queues them sequentially with look-ahead (plays segment N while generating N+1).

## Job input

```json
{
  "text": "…",            // required, max 8000 chars (one segment)
  "clone_url": "https://…",  // optional reference sample (zero-shot voice clone)
  "language": "it",       // Chatterbox language id (default it)
  "speed": 1.0,           // 0.5-2.0
  "exaggeration": 0.5,    // emotion control
  "cfg_weight": 0.5,
  "temperature": 0.8
}
```

## Output

```json
{ "audio_b64": "…", "duration_s": 123.4, "chunks": 3 }
```

mp3 mono 64 kbps, loudness-normalized (-19 LUFS). A 2-minute segment ≈ 1 MB.

## Pipeline

1. Sentence-boundary chunking (~1200 chars per chunk) for prosody quality
2. Per-chunk generation with a consistent voice (same reference sample across chunks)
3. Concat with 80 ms gaps → loudnorm → optional `atempo` speed → mp3

## Deployment

RunPod Hub build from this repo. GPU: any (RTX 4000 Ada / 4090 / Blackwell, ~4-6 GB VRAM).
FlashBoot + idleTimeout ~5 min keeps the worker warm during a reading session.

Cost: ~$0.3-0.5 per hour of audio generated.
