"""Run one local synthesis command and record time, real-time factor and peak memory.

Example: python measure_run.py --audio NEW.wav --report NEW.json --label qwen-en-01 -- \
    python voice_qwen.py ... --output NEW.wav
"""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import time

from studio import destination, duration

def peak_child_memory_mib():
    try:
        import resource
    except ImportError:  # Windows has no resource module.
        return None
    peak = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    return round(peak / (2**20 if sys.platform == "darwin" else 2**10), 1)

def measure(command, audio, label):
    if Path(audio).exists():
        raise FileExistsError("Audio output already exists; use a fresh path so the run is really measured")
    started = time.perf_counter()
    subprocess.run(command, check=True)
    elapsed = time.perf_counter() - started
    # Read memory before ffprobe runs, because it is also a child process.
    memory = peak_child_memory_mib()
    seconds = duration(str(audio))
    return {
        "label": label,
        "elapsed_seconds": round(elapsed, 3),
        "audio_seconds": round(seconds, 3),
        "real_time_factor": round(elapsed / seconds, 3),
        "peak_process_memory_mib": memory,
        "gpu_memory_measured": False,
        "note": "Elapsed time includes model loading. Speed and memory only; listening review is separate.",
    }

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--audio", required=True, help="WAV path that the command will create")
    p.add_argument("--report", required=True, help="New JSON report path")
    p.add_argument("--label", required=True, help="Short run name; do not include private details")
    p.add_argument("command", nargs=argparse.REMAINDER)
    a = p.parse_args()
    command = a.command[1:] if a.command[:1] == ["--"] else a.command
    if not command:
        p.error("Add the synthesis command after --")
    try:
        report = destination(a.report, ".json")
        result = measure(command, a.audio, a.label)
        with open(report, "x", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
    except subprocess.CalledProcessError as exc:
        # Do not echo the command: its arguments can hold private paths.
        p.exit(1, f"Error: command failed with exit code {exc.returncode}\n")
    except (OSError, ValueError, KeyError) as exc:
        p.exit(1, f"Error: {exc}\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
