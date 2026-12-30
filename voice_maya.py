"""Experimental adapter following Maya 2 Native model card; not hardware-tested."""
import argparse
from pathlib import Path
from studio import existing, destination

LANGUAGES = ("as", "bn", "en", "gu", "hi", "kn", "ml", "mr", "or", "pa", "ta", "te")

def main():
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("reference", "reference-text-file", "text-file", "output"):
        p.add_argument("--" + arg, required=True)
    p.add_argument("--reference-language", choices=LANGUAGES, required=True)
    p.add_argument("--language", choices=LANGUAGES, required=True)
    p.add_argument("--confirm-permission", action="store_true")
    a = p.parse_args()
    if not a.confirm_permission:
        p.error("Confirm you own the voice or have explicit permission for this use.")
    ref = existing(a.reference)
    transcript = Path(existing(a.reference_text_file)).read_text(encoding="utf-8").strip()
    text = Path(existing(a.text_file)).read_text(encoding="utf-8").strip()
    if not transcript or not text:
        p.error("Reference transcript and script must not be empty.")
    output = destination(a.output, ".wav")
    import soundfile as sf
    from maya3 import Maya3TTS
    import tempfile
    import os
    tts = Maya3TTS.from_pretrained("maya-research/maya2-native", max_seats=1)
    fd, tmp = tempfile.mkstemp(suffix=".wav", dir=Path(output).parent)
    os.close(fd)
    try:
        tts.register_voice("local_voice", ref_audio=ref, ref_text=transcript, lang=a.reference_language)
        audio = tts.generate(text, lang=a.language, voice="local_voice", normalize=True)
        sf.write(tmp, audio, 24000)
        os.link(tmp, output)
        print(output)
    finally:
        Path(tmp).unlink(missing_ok=True)
        tts.close()

if __name__ == "__main__":
    main()
