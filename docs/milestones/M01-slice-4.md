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

- The calls in voice_qwen.py match the qwen-tts 0.1.1 function signatures. Its use in a real run is under Evidence.
- tinyasr 0.2.0 has wheels for Linux x86-64 and Apple silicon macOS only. There is no Windows wheel.
- tinyasr pins its recognizers to upstream commit `b96f6cd1c8d98f86b74098f58cad70a89b64b7c6`: `en-es-it-pt` (`7f2dcfcf16abd076769291aff538afa48ae08697c1ec69b90c7b9896f28b2e20`), `ta-te-kn-ml` (`650a602c38c3472f0edc7aed79419fa059dc1b8887dc2e49e2333503add04853`) and `silero_vad` (`4f4fd094f7d05a852d037c5c190c91fd2c0b87047f4f788da63ad7322e7fbc13`). Its notice says the recognizers are GPL-3.0-or-later.
- This is an interface and version check, not a security audit or legal clearance.

## Model revisions looked up on 2026-12-30

| Model | Revision | Main weight SHA-256 | Declared license |
|---|---|---|---|
| [IndicF5](https://huggingface.co/ai4bharat/IndicF5) | `fb652a96e508091045890dae5bb99fe511facbcf` | `ba7f3671180fb7784e24bd1dafc96e729a38ce02e7f6d3877cdef32525a1865c` | MIT, gated: accept terms and sign in |
| [Qwen3-TTS 0.6B Base](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-0.6B-Base) | `5d83992436eae1d760afd27aff78a71d676296fc` | `180b3b10eb1c9f1b4db7806d5475bae3071c0243c299d49926bab1da3b6946f6` | Apache-2.0 |
| [Qwen3-TTS 1.7B Base](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-Base) | `fd4b254389122332181a7c3db7f27e918eec64e3` | `38fc7fc51c5e776e840414b6fd443962e9411b9654888fd7913e4da643cb857c` | Apache-2.0 |
| [Maya 2 Native](https://huggingface.co/maya-research/maya2-native) | `87a83efdd6551e038246b6b37836a6264713eec3` | shard 1 `a6f3488abb925ec758a3e6908ffa105f4b2db93662e1471be6819111196c7f8c`, shard 2 `5e3bfab00767a3035a93f527c6021e7ab01988d63ddf137ccbf1edb13e4d75d2` | Apache-2.0; its Mimi codec is CC-BY-4.0 |

These are versions to review, not approved versions. The model code was not audited.

The Maya card could be read this time. It lists Tamil and English, voice cloning with a 3 to 10 second reference, Linux, Python 3.10 to 3.12, NVIDIA CUDA 12.8 and a 12 GB or larger GPU. It reports no cloning benchmark. That makes it a candidate for both languages if the target hardware fits. voice_maya.py now runs offline, so the model, Mimi and ECAPA snapshots must be cached first. Mimi and ECAPA revisions are not pinned yet.

## Evidence
- tests/browser.e2e.cjs passed in real Chromium with a fake microphone, and prepare-profile accepted the files it saved.
- asr_tinyasr.py and caption_draft.py ran with the real English model on robotic espeak-ng speech. One word of 20 was wrong ("review" became "remute"), so the captions need human review.
- voice_qwen.py synthesized real English speech on a 4-core cloud CPU with the pinned 0.6B weights, whose hashes matched. The reference was espeak-ng speech, not a person. TinyASR transcribed all 10 words of the new script correctly.
  - 3.52 s of audio took 42.1 s including model load (real-time factor 11.96). Peak process memory was 6447 MiB. This is one run on shared hardware, not the target machine.
  - Packages: qwen-tts 0.1.1, torch 2.16.0, torchaudio 2.11.1, transformers 4.57.3, accelerate 1.12.0, librosa 1.1.0, soundfile 0.14.0, onnxruntime 1.32.0, einops 0.8.2, sox 1.5.0, numpy 2.5.5, on Python 3.13.
  - Similarity to a real voice, accent and naturalness were not judged. The SoX program was missing, which gave a warning only.
- The Tamil model loaded and ran, but recognized no usable text in four espeak-ng samples. Tamil captions are unproven until a real recording is tried.
- The adapter dropped TinyASR's `join` marker, which would have put a space inside joined words. This slice fixes it.

## Still open
No model code has been audited. No real person's voice has been cloned, and no Tamil speech has been synthesized. Real authorized recordings, target hardware and owner review are still needed.
