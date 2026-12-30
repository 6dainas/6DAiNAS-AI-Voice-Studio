# M01 slice 4 — From browser profile to measured model run

## Flow
1. Open web/index.html, record or choose the reference, then save the audio and the profile JSON to a private folder.
2. `python studio.py prepare-profile --profile voice-profile.json --audio reference.webm --out NEW_PRIVATE_DIR` writes `reference.wav` (mono 24 kHz), `reference.txt`, `script.txt` and `manifest.json`. It refuses a profile without confirmed voice permission and never overwrites. Read `flags` in the manifest and listen to the WAV before use.
3. Run the adapter named in the manifest through the measuring wrapper. For English:

       python measure_run.py --audio out.wav --report run.json --label qwen-en-01 -- python voice_qwen.py --model-dir MODEL --device cuda:0 --reference DIR/reference.wav --reference-text-file DIR/reference.txt --text-file DIR/script.txt --output out.wav --confirm-permission --confirm-reviewed-model-code

   The report has elapsed time (including model load), real-time factor and peak process memory. Memory is blank on Windows. GPU memory is not measured.

## Published packages inspected on 2026-12-30

| Package | Version | SHA-256 of wheel | Declared license |
|---|---|---|---|
| [qwen-tts](https://pypi.org/project/qwen-tts/) | 0.1.1 | `11a290d8dabc7ef91a90c54478c8ab19b3edb1d85c0882313721892bdc4af15d` | Apache-2.0 |
| [tinyasr](https://pypi.org/project/tinyasr/) (Linux x86-64) | 0.2.0 | `f0b7bf42a086c3a5d5bd6f2aa55eabb16ce335faea4ce06a9b89802aa695eebd` | GPL-3.0-or-later |

- The calls in voice_qwen.py match the qwen-tts 0.1.1 function signatures. The package was read, not run.
- tinyasr 0.2.0 has wheels for Linux x86-64 and Apple silicon macOS only. There is no Windows wheel.
- tinyasr pins its recognizers to upstream commit `b96f6cd1c8d98f86b74098f58cad70a89b64b7c6`: `en-es-it-pt` (`7f2dcfcf16abd076769291aff538afa48ae08697c1ec69b90c7b9896f28b2e20`), `ta-te-kn-ml` (`650a602c38c3472f0edc7aed79419fa059dc1b8887dc2e49e2333503add04853`) and `silero_vad` (`4f4fd094f7d05a852d037c5c190c91fd2c0b87047f4f788da63ad7322e7fbc13`). Its notice says the recognizers are GPL-3.0-or-later.
- This is an interface and version check, not a security audit or legal clearance.

## Evidence
- tests/browser.e2e.cjs passed in real Chromium with a fake microphone, and prepare-profile accepted the files it saved.
- asr_tinyasr.py and caption_draft.py ran with the real English model on robotic espeak-ng speech. One word of 20 was wrong ("review" became "remute"), so the captions need human review.
- The Tamil model loaded and ran, but recognized no usable text in four espeak-ng samples. Tamil captions are unproven until a real recording is tried.
- The adapter dropped TinyASR's `join` marker, which would have put a space inside joined words. This slice fixes it.

## Still open
IndicF5 and Qwen3-TTS weights are not pinned and no voice has been synthesized. Real authorized recordings, target hardware and owner review are still needed.
