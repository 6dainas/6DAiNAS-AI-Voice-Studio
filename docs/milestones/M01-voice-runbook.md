# M01 voice evaluation — 2026-12-30

Source: https://huggingface.co/ai4bharat/IndicF5 (MIT tag; gated access and explicit voice-permission terms). The model card now recommends Indic-Speak for TTS; its personal voice-cloning capability has not been established, so do not substitute it without testing. English candidate: https://github.com/QwenLM/Qwen3-TTS (Base models). Maya model card could not be independently retrieved today; do not run the existing experimental adapter until re-audited and pinned.

## First local run
1. Run python preflight.py. Inspect privately; do not commit machine-specific evidence.
2. Record clean authorized Tamil and English reference clips and exact transcripts. Capture several 5–15 second takes in a quiet room, no music. Keep original recordings privately.
3. Run python studio.py prepare-reference --input RAW.wav --output REF.wav, then python reference_qc.py REF.wav. Flags are advisory; listen for background noise and clipping.
4. Obtain IndicF5 snapshot with access accepted, audit all executable model code/dependencies, pin revisions and prepare an offline isolated worker with read-only reference input, no secrets and no network. Offline environment flags are not a security sandbox. After review, use voice_indicf5.py --help. Actual inference is not yet verified. No downloads triggered in CI.
5. Compare held-out Tamil/English recordings: speaker similarity, accent, naturalness, pronunciation, completeness, pacing (1–5 each), record inference time, duration and RTF. Proposed gate: owner approval, each dimension >=4, no material errors. Test Tanglish separately.
6. Export reviewed narration for parent integration. Do not commit the reference or resulting audio.

M01 acceptance is blocked until actual owner-authorized references, reviewed dependencies and inference hardware are available. This runbook is a proposal, not test evidence.
