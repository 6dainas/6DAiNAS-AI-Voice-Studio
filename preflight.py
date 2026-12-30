"""Read-only, local capability inventory; no downloads, identifiers or environment dump."""
import json
import os
import platform
import shutil
import subprocess
import sys

def run(args):
    try:
        p=subprocess.run(args, capture_output=True,text=True,timeout=10,check=True)
        return p.stdout.strip()
    except (OSError,subprocess.SubprocessError):
        return None

def inventory():
    ffmpeg=run(["ffmpeg","-version"])
    ffprobe=run(["ffprobe","-version"])
    enc=run(["ffmpeg","-hide_banner","-encoders"]) or ""
    gpu=run(["nvidia-smi","--query-gpu=name,memory.total,driver_version","--format=csv,noheader,nounits"])
    ram=None
    try: ram=round(os.sysconf("SC_PHYS_PAGES")*os.sysconf("SC_PAGE_SIZE")/2**30,2)
    except (AttributeError,ValueError,OSError): pass
    return {"os":platform.system(),"architecture":platform.machine(),"logical_cpus":os.cpu_count(),
            "python":platform.python_version(),"ram_gib":ram,
            "free_working_disk_gib":round(shutil.disk_usage(".").free/2**30,2),
            "ffmpeg":ffmpeg.splitlines()[0] if ffmpeg else None,
            "ffprobe":ffprobe.splitlines()[0] if ffprobe else None,
            "h264_encoder": "libx264" in enc, "aac_encoder": " aac " in enc,
            "nvidia_query_result": gpu.splitlines() if gpu else None,
            "note":"Missing NVIDIA result is not proof that no accelerator exists. No model inference attempted."}

if __name__=="__main__": print(json.dumps(inventory(),indent=2))
