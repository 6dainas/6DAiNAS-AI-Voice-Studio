"""Experimental English voice cloning with an audited local Qwen3-TTS Base checkpoint."""
import argparse
import os
import tempfile
from pathlib import Path
from studio import existing, destination

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ("model-dir","reference","reference-text-file","text-file","output"):
        p.add_argument("--"+arg,required=True)
    p.add_argument("--device",choices=("cpu","cuda:0"),required=True)
    p.add_argument("--confirm-permission",action="store_true")
    p.add_argument("--confirm-reviewed-model-code",action="store_true")
    a=p.parse_args()
    if not (a.confirm_permission and a.confirm_reviewed_model_code):
        p.error("Voice permission and reviewed model dependencies required")
    model_dir=Path(a.model_dir).resolve(strict=True)
    if not model_dir.is_dir() or not (model_dir/"config.json").is_file():
        p.error("Supply an audited local Base checkpoint")
    reference=existing(a.reference)
    transcript=Path(existing(a.reference_text_file)).read_text(encoding="utf-8").strip()
    script=Path(existing(a.text_file)).read_text(encoding="utf-8").strip()
    if not transcript or not script: p.error("Empty transcript or script")
    output=destination(a.output,".wav")
    os.environ["HF_HUB_OFFLINE"]="1"
    os.environ["TRANSFORMERS_OFFLINE"]="1"
    import numpy as np
    import torch
    import soundfile as sf
    from qwen_tts import Qwen3TTSModel
    if a.device=="cuda:0" and not torch.cuda.is_available():
        p.error("CUDA not available")
    model=Qwen3TTSModel.from_pretrained(str(model_dir),device_map=a.device,
        dtype=torch.float32 if a.device=="cpu" else torch.float16)
    waves,sr=model.generate_voice_clone(text=script,language="English",ref_audio=reference,ref_text=transcript)
    if len(waves)!=1 or not isinstance(sr,int) or sr<=0:
        raise ValueError("Unexpected model output")
    audio=np.asarray(waves[0],dtype=np.float32).squeeze()
    if audio.ndim!=1 or audio.size==0 or not np.isfinite(audio).all() or np.max(np.abs(audio))>1:
        raise ValueError("Invalid model audio")
    fd,tmp=tempfile.mkstemp(suffix=".wav",dir=Path(output).parent)
    os.close(fd)
    try:
        sf.write(tmp,audio,sr,subtype="PCM_16")
        os.link(tmp,output)
    finally:
        Path(tmp).unlink(missing_ok=True)
    print(output)
if __name__=="__main__": main()
