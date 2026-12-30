"""Experimental offline IndicF5 adapter. Execute only audited local model code."""
import argparse
import os
import tempfile
from pathlib import Path
from studio import existing, destination

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ("model-dir","reference","reference-text-file","text-file","output"):
        p.add_argument("--"+arg,required=True)
    p.add_argument("--confirm-permission",action="store_true")
    p.add_argument("--confirm-reviewed-model-code",action="store_true")
    a=p.parse_args()
    if not (a.confirm_permission and a.confirm_reviewed_model_code):
        p.error("Explicit voice permission and reviewed local model code are required.")
    model_dir=Path(a.model_dir).resolve(strict=True)
    if not model_dir.is_dir() or not (model_dir/"config.json").is_file():
        p.error("Provide a reviewed, pinned local model snapshot.")
    reference=existing(a.reference)
    text=Path(existing(a.text_file)).read_text(encoding="utf-8").strip()
    transcript=Path(existing(a.reference_text_file)).read_text(encoding="utf-8").strip()
    if not text or not transcript: p.error("Text and reference transcript must not be empty.")
    output=destination(a.output,".wav")
    os.environ["HF_HUB_OFFLINE"]="1"
    os.environ["TRANSFORMERS_OFFLINE"]="1"
    import numpy as np
    import soundfile as sf
    from transformers import AutoModel
    model=AutoModel.from_pretrained(str(model_dir),trust_remote_code=True,local_files_only=True)
    raw=np.asarray(model(text,ref_audio_path=reference,ref_text=transcript))
    if raw.dtype==np.int16: raw=raw.astype(np.float32)/32768.0
    audio=np.asarray(raw,dtype=np.float32).squeeze()
    if audio.ndim!=1 or audio.size==0 or not np.isfinite(audio).all() or np.max(np.abs(audio))>1.0:
        raise ValueError("Invalid or out-of-range model waveform")
    fd,tmp=tempfile.mkstemp(suffix=".wav",dir=Path(output).parent)
    os.close(fd)
    try:
        sf.write(tmp,audio,24000,subtype="PCM_16")
        os.link(tmp,output)
    finally: Path(tmp).unlink(missing_ok=True)
    print(output)

if __name__=="__main__": main()
