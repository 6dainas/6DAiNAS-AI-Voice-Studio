"""Experimental optional TinyASR Python adapter, using only reviewed local model files."""
import argparse
import json
from pathlib import Path
from studio import existing
from caption_draft import cues
from studio import duration

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ("audio","model","vad","output"):
        p.add_argument("--"+arg,required=True)
    p.add_argument("--language",choices=("ta","en"),required=True)
    p.add_argument("--confirm-reviewed-dependency",action="store_true")
    a=p.parse_args()
    if not a.confirm_reviewed_dependency: p.error("Review and pin the optional dependency and model licenses first")
    audio,model_path,vad=map(existing,(a.audio,a.model,a.vad))
    out=Path(a.output).resolve()
    if out.exists(): raise FileExistsError(out)
    if out.suffix!=".json": p.error("JSON output required")
    from tinyasr import Model
    model=Model(model_path,vad=vad,offline=True)
    result=model.transcribe(audio,language=a.language)
    words=[{"start":float(w.start),"end":float(w.end),"text":w.text,"join":bool(w.join)} for w in result.words]
    if not words: p.exit(1,"No speech recognized. Check the audio, language and model file.\n")
    cues(words,duration(audio))
    with out.open("x",encoding="utf-8") as f: json.dump(words,f,ensure_ascii=False,indent=2)
    print(out)
if __name__=="__main__": main()
