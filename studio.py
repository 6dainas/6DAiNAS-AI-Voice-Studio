"""Trusted-local audio reference preparation."""
import argparse
import json
import math
from pathlib import Path
import subprocess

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
    import tempfile
    import os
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

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("prepare-reference")
    p.add_argument("--input", required=True)
    p.add_argument("--output", required=True)
    a = parser.parse_args()
    try:
        print(prepare_reference(a.input, a.output))
    except (ValueError, OSError, subprocess.CalledProcessError, KeyError) as exc:
        parser.exit(1, f"Error: {exc}\n")

if __name__ == "__main__":
    main()
