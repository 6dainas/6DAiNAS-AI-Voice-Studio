# M01 slice 2 — English synthesis and draft captions

Qwen3-TTS upstream documents reference-audio and reference-transcript cloning on Base checkpoints: https://github.com/QwenLM/Qwen3-TTS#voice-clone. New voice_qwen.py accepts a local reviewed snapshot and returns WAV at the model's output rate. CPU and CUDA choices are experimental; real inference, memory and quality remain untested. Do not infer Tamil support from English cloning.

TinyASR optional adapter: https://pypi.org/project/tinyasr/. This independent binding declares GPL-3.0-or-later; the original repository license was previously Apache-2.0. Check current upstream and exact versions independently before any distribution. No mandatory dependency, wheel installation or bundled weight is introduced. For real inference use a separate Python 3.12+ environment on supported hardware; explicitly audited local recognizer and VAD files. Offline flags are not process isolation. The current CI exercises only the pure-Python caption conversion.

Flow:
1. voice_qwen.py --help (English) or voice_indicf5.py --help (Tamil).
2. asr_tinyasr.py --audio narration.wav --model LOCAL_MODEL --vad LOCAL_VAD --language en --output words.json --confirm-reviewed-dependency.
3. caption_draft.py --audio narration.wav --words-json words.json --out NEW_PRIVATE_DIR.
4. Review transcription against script and actual speech; correct Tamil/English punctuation, spacing, line lengths and timing. Save a separate approved SRT for rendering. Draft captions do not establish approval.

All inputs and outputs are private. No live downloads, model inference, caption accuracy claim or commercial license clearance in this slice.
