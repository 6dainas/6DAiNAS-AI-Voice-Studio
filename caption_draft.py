"""Convert offline ASR word timings to draft SRT/VTT; always require editorial review."""
import argparse
import json
import math
import os
from pathlib import Path
import tempfile
from studio import existing, duration

def merge_joined(words):
    """Attach recognizer fragments marked join=True to the preceding word."""
    merged=[]
    for w in words:
        if w.get("join") and merged:
            last=merged[-1]
            if float(w["start"])<float(last["end"])-0.05: raise ValueError("Overlapping or unordered timestamps")
            merged[-1]={**last,"end":w["end"],"text":str(last["text"])+str(w["text"])}
        else: merged.append(dict(w))
    return merged

def cues(words, seconds, max_chars=42, max_seconds=4.5):
    if not math.isfinite(seconds) or seconds<=0: raise ValueError("Invalid duration")
    groups=[]; group=[]; previous_end=0
    for w in merge_joined(words):
        start,end=float(w["start"]),float(w["end"])
        text=" ".join(str(w["text"]).split())
        if not text or not math.isfinite(start) or not math.isfinite(end) or start<0 or end<=start or end>seconds+0.05:
            raise ValueError("Invalid word timing/text")
        if start<previous_end-0.05: raise ValueError("Overlapping or unordered timestamps")
        start=max(start,previous_end); end=min(end,seconds)
        # Quantize once to avoid SRT overlap or zero-length cues.
        s,e=round(start*1000),round(end*1000)
        if e<=s: raise ValueError("Word too short after quantization")
        if group:
            length=sum(len(x[2]) for x in group)+len(group)+len(text)
            if length>max_chars or e-group[0][0]>max_seconds*1000 or s-group[-1][1]>700:
                groups.append(group); group=[]
        group.append((s,e,text)); previous_end=end
    if group: groups.append(group)
    if not groups: raise ValueError("No speech recognized")
    return [(g[0][0],g[-1][1]," ".join(x[2] for x in g)) for g in groups]

def stamp(ms,sep):
    h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); s,ms=divmod(ms,1000)
    return f"{h:02d}:{m:02d}:{s:02d}{sep}{ms:03d}"

def serialize(items,vtt=False):
    sep="." if vtt else ","
    blocks=[]
    for i,(s,e,t) in enumerate(items,1):
        # Treat recognized text as text, not subtitle markup.
        t=t.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
        blocks.append(("" if vtt else f"{i}\n")+f"{stamp(s,sep)} --> {stamp(e,sep)}\n{t}")
    return ("WEBVTT\n\n" if vtt else "")+"\n\n".join(blocks)+"\n"

def write_new(path,text):
    with Path(path).open("x",encoding="utf-8") as f: f.write(text)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--audio",required=True)
    p.add_argument("--words-json",required=True,help="Local JSON array of start/end/text entries")
    p.add_argument("--out",required=True,help="Fresh private output directory")
    a=p.parse_args()
    audio=existing(a.audio)
    words=json.loads(Path(existing(a.words_json)).read_text(encoding="utf-8"))
    items=cues(words,duration(audio))
    out=Path(a.out).resolve(); out.mkdir(mode=0o700,parents=True,exist_ok=False)
    write_new(out/"draft.srt",serialize(items))
    write_new(out/"draft.vtt",serialize(items,True))
    write_new(out/"review.json",json.dumps({"review_required":True,"approved":False,"cues":len(items)},indent=2))
if __name__=="__main__": main()
