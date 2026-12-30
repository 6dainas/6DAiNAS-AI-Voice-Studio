"""Inspect a prepared PCM16 WAV locally. Heuristics are not voice-quality acceptance."""
import argparse
import json
import math
import struct
import wave
from pathlib import Path

def inspect(path):
    with wave.open(str(path), "rb") as f:
        rate, channels, width, frames = f.getframerate(), f.getnchannels(), f.getsampwidth(), f.getnframes()
        if (rate, channels, width) != (24000, 1, 2) or not frames:
            raise ValueError("Expected nonempty mono PCM16 24 kHz WAV")
        count = peak = clipped = quiet = squares = 0
        while True:
            data = f.readframes(24000)
            if not data:
                break
            for (x,) in struct.iter_unpack("<h", data):
                count += 1
                a = abs(x)
                peak = max(peak, a)
                clipped += a >= 32760
                quiet += a <= 104
                squares += x*x
        if count != frames:
            raise ValueError("Truncated WAV")
    rms = math.sqrt(squares/count)/32768
    seconds = count/rate
    flags = []
    if seconds < 3: flags.append("short_reference")
    if clipped/count > 0.001: flags.append("clipping")
    if rms < 0.0032: flags.append("very_quiet")
    if quiet/count > 0.9: flags.append("mostly_quiet_samples")
    return {"duration_seconds": round(seconds,4), "sample_rate": rate, "channels": channels,
            "peak_dbfs": round(20*math.log10(peak/32768),2) if peak else None,
            "rms_dbfs": round(20*math.log10(rms),2) if rms else None,
            "clipped_fraction": round(clipped/count,6), "quiet_sample_fraction": round(quiet/count,6),
            "flags": flags, "human_review_required": True}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("wav",type=Path)
    a=p.parse_args()
    try: print(json.dumps(inspect(a.wav),indent=2))
    except (OSError,ValueError,wave.Error) as e: p.exit(1,f"Invalid reference: {e}\n")

if __name__=="__main__": main()
