# Changelog

## v0.1.2

Voice name tags — `resolve_voice` strips a leading `[TAG] - ` prefix from the `voice` param before resolving the preset, so ForgeHub can show voices grouped by language (`[EN · American Male] - american_male`) while the wire value stays the HF preset name. Untagged names keep working unchanged.

## v0.1.1

Initial public release — Qwen3-TTS 1.7B worker: preset voices from the HF garage (`voices/chatterbox/<name>.wav` + optional `.txt` transcript), `clone_url` references, VoiceDesign via `design_instruct`, sentence chunking up to 8000 chars per segment, mp3 output.
