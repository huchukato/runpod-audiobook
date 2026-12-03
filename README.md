![Audiobook TTS — Chatterbox Multilingual V3](https://raw.githubusercontent.com/huchukato/runpod-audiobook/master/media/banner.jpeg)

# Audiobook TTS — Chatterbox Multilingual V3 Serverless Worker

[![Runpod](https://api.runpod.io/badge/huchukato/runpod-audiobook)](https://console.runpod.io/hub)

A lean [Runpod Serverless](https://docs.runpod.io/serverless/overview) worker for **audiobook-grade text-to-speech**: one job = one segment (1-3 minutes of audio), sentence-boundary chunking for natural prosody, consistent voice across chunks, loudness-normalized mp3. Powered by **Chatterbox Multilingual V3** (0.5B, 23 languages, MIT) with **weights baked into the image** — no ComfyUI, no network volume, cold start in ~30s. Built for the [ForgeHub](https://github.com/huchukato/ForgeHub) audiobook reader, but the endpoint speaks plain Runpod API.

[![Download ForgeHub](https://raw.githubusercontent.com/huchukato/runpod-audiobook/master/media/forgehub-release.jpeg)](https://github.com/huchukato/ForgeHub/releases/latest)

## Deploy

1. Click **Deploy** → endpoint → **Edit** → set **Max workers = 1** and **Idle timeout ≈ 300s** (keeps the worker warm during a reading session).
2. **No network volume needed** — model weights ship inside the image. Any GPU with ≥8GB VRAM works (RTX 3090 / 4090 class is plenty).
3. Call it via the Runpod API or ForgeHub below — the reader panel splits your EPUB/PDF into segments and queues them with look-ahead playback.

## Job input

```json
{
  "input": {
    "text": "…one segment, max 8000 chars…",
    "voice": "francesco_pannofino",
    "clone_url": "https://…",   // optional, overrides voice
    "language": "it",
    "speed": 1.0,
    "exaggeration": 0.5,
    "cfg_weight": 0.5,
    "temperature": 0.8
  }
}
```

## Output

```json
{ "audio_b64": "…", "duration_s": 123.4, "chunks": 3 }
```

mp3 mono 64 kbps, normalized to -19 LUFS — a 2-minute segment is ~1 MB.

## Voice presets

Zero-shot cloning: a preset is a 15-20s reference sample hosted on [huchukato/garage](https://huggingface.co/huchukato/garage/tree/main/voices/chatterbox) — adding a voice means dropping a file there, no code changes. `clone_url` accepts any sample URL.

| Voice | Source |
| --- | --- |
| `francesco_pannofino` | Sherlock Holmes (Italian) |
| `riccardo_ricobello` | Notturno — Dark Tales (Italian) |
| `alba_rohrwacher` | Racconti di Anne Frank (Italian) |
| `gianandrea_muie` | Il varco degli dèi selvaggi (Italian) |
| `michele_maggiore` | Non si uccide il primo che passa (Italian) |

## Pipeline

1. Sentence-boundary chunking (~1200 chars/chunk) for prosody quality
2. Per-chunk generation with a consistent voice (same reference sample)
3. Concat with 80 ms gaps → loudnorm → optional `atempo` speed → mp3

## Requirements

- **GPU**: any (RTX 3090 / 4090 class recommended) — the 0.5B model needs ~6GB VRAM
- **Storage**: none — weights are baked in the image (~6GB)
- **CUDA**: 12.6+ hosts (runs fine on CUDA 13 drivers)

## Companion stack

- 🏠 App: [ForgeHub](https://github.com/huchukato/ForgeHub) — one UI for all endpoints, audiobook reader included
- 📦 Templates + provisioning: [ComfyUI-Garage](https://github.com/huchukato/ComfyUI-Garage)
- 🤗 Voice presets live in [huchukato/garage](https://huggingface.co/huchukato/garage/tree/main/voices/chatterbox)

*MIT licensed — Chatterbox weights are MIT (Resemble AI).*
