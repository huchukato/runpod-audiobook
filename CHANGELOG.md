# Changelog

## v0.1.6

- Branding: new media banner (Audiobook TTS); Ko-fi badge aligned to shields.io for-the-badge style

## v0.1.5

Qwen3-TTS model now loads with `attn_implementation="flash_attention_2"` (the 0.1.4 image ships the wheel but the model still ran SDPA) — faster autoregressive codec decode. Kokoro `KPipeline` gets `repo_id="hexgrad/Kokoro-82M"` explicitly, silencing the defaulting warning.

## v0.1.4

Qwen3-TTS chunk synthesis now batches (up to 8 chunks per `generate_voice_clone` call) instead of one sequential call per chunk — was ~2 min per chunk on a 24GB GPU. Image also installs sox/libsox (silences the qwen_tts SoX warning) and the prebuilt flash-attn 2.8.3 wheel for torch 2.9, speeding the whisper reference encoder.

## v0.1.3

Second engine: `engine: "kokoro"` routes the job to Kokoro-82M (baked weights, espeak-ng phonemizer) with seven preset voices — `im_nicola`/`if_sara` (IT), `am_adam`/`af_heart`/`af_nova` (EN-US), `bm_george`/`bf_emma` (EN-GB). Presets only on this engine: `clone_url`/`design_instruct`/`ref_text` stay Qwen3-TTS features. Chunking, loudnorm mp3 output and `speed` are shared across engines; `engine` defaults to `qwen3` so existing jobs are unchanged.

## v0.1.2

Voice name tags — `resolve_voice` strips a leading `[TAG] - ` prefix from the `voice` param before resolving the preset, so ForgeHub can show voices grouped by language (`[EN · American Male] - american_male`) while the wire value stays the HF preset name. Untagged names keep working unchanged.

## v0.1.1

Initial public release — Qwen3-TTS 1.7B worker: preset voices from the HF garage (`voices/chatterbox/<name>.wav` + optional `.txt` transcript), `clone_url` references, VoiceDesign via `design_instruct`, sentence chunking up to 8000 chars per segment, mp3 output.
