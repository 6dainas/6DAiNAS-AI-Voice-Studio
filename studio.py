"""Trusted-local audio reference preparation."""
import argparse
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from reference_qc import inspect

ADAPTERS = {"ta": "voice_indicf5.py", "en": "voice_qwen.py"}
MAX_PROFILE_BYTES = 1024 * 1024

def existing(value):
    p = Path(value).expanduser().resolve(strict=True)
    if not p.is_file():
        raise ValueError(f"Not a file: {p}")
    return str(p)

def destination(value, suffix):
    p = Path(value).expanduser().resolve()
    if p.suffix.lower() != suffix:
        raise ValueError(f"Output must end in {suffix}")
    if p.exists():
        raise FileExistsError(f"Refusing to overwrite {p}")
    p.parent.mkdir(parents=True, exist_ok=True)
    return str(p)

def probe(path):
    return json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path
    ], text=True))

def duration(path):
    meta = probe(path)
    if not any(s.get("codec_type") == "audio" for s in meta.get("streams", [])):
        raise ValueError("Narration requires an audio stream")
    d = float(meta["format"]["duration"])
    if not math.isfinite(d) or d <= 0:
        raise ValueError("Invalid audio duration")
    return d

def execute(args, output):
    fd, tmp = tempfile.mkstemp(prefix=".studio-", suffix=Path(output).suffix, dir=Path(output).parent)
    os.close(fd)
    try:
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args, tmp], check=True)
        os.link(tmp, output)
    finally:
        Path(tmp).unlink(missing_ok=True)
    return output

def prepare_reference(source, output):
    source = existing(source)
    duration(source)
    output = destination(output, ".wav")
    return execute(["-i", source, "-map", "0:a:0", "-ac", "1", "-ar", "24000", "-c:a", "pcm_s16le"], output)

def load_profile(path):
    """Validate a profile exported by the browser workspace (schema_version 1)."""
    path = Path(existing(path))
    if path.stat().st_size > MAX_PROFILE_BYTES:
        raise ValueError("Profile is too large")
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or data.get("schema_version") != 1:
        raise ValueError("Unsupported profile; expected schema_version 1")
    if data.get("rights_confirmed") is not True:
        raise ValueError("Profile does not confirm voice permission")
    if data.get("reference_language") not in ADAPTERS:
        raise ValueError("Profile language must be ta or en")
    for key in ("profile_name", "reference_transcript", "script"):
        if not isinstance(data.get(key), str) or not data[key].strip():
            raise ValueError(f"Profile field is empty: {key}")
    return data

def prepare_profile(profile, audio, out):
    """Turn an exported profile and its recording into inputs for a voice adapter."""
    data = load_profile(profile)
    audio = existing(audio)
    out = Path(out).expanduser().resolve()
    if out.exists():
        raise FileExistsError(f"Refusing to overwrite {out}")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.mkdir(mode=0o700)
    try:
        wav = prepare_reference(audio, out / "reference.wav")
        transcript, script = data["reference_transcript"].strip(), data["script"].strip()
        (out / "reference.txt").write_text(transcript + "\n", encoding="utf-8")
        (out / "script.txt").write_text(script + "\n", encoding="utf-8")
        quality = inspect(wav)
        if " ".join(transcript.split()) == " ".join(script.split()):
            quality["flags"].append("script_matches_reference_transcript")
        report = {
            "schema_version": 1,
            "profile_name": data["profile_name"].strip(),
            "language": data["reference_language"],
            "adapter": ADAPTERS[data["reference_language"]],
            "reference_quality": quality,
            "voice_clone_verified": False,
        }
        (out / "manifest.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except BaseException:
        shutil.rmtree(out)
        raise
    return report

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("prepare-reference")
    p.add_argument("--input", required=True)
    p.add_argument("--output", required=True)
    p = sub.add_parser("prepare-profile", help="Build adapter inputs from a browser profile export")
    p.add_argument("--profile", required=True)
    p.add_argument("--audio", required=True)
    p.add_argument("--out", required=True, help="Fresh private output directory")
    a = parser.parse_args()
    try:
        if a.command == "prepare-profile":
            print(json.dumps(prepare_profile(a.profile, a.audio, a.out), ensure_ascii=False, indent=2))
        else:
            print(prepare_reference(a.input, a.output))
    except (ValueError, OSError, subprocess.CalledProcessError, KeyError) as exc:
        parser.exit(1, f"Error: {exc}\n")

if __name__ == "__main__":
    main()
