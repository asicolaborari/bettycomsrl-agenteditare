"""Scurtează pauzele din voce: orice liniște > MAX devine KEEP. Recalculează timings/words.
python tools/pauze.py audio [--max 0.22 --keep 0.12 --tempo 1.0]"""
import argparse, json, os, subprocess
import numpy as np, soundfile as sf
ap=argparse.ArgumentParser(); ap.add_argument("d"); ap.add_argument("--max",type=float,default=0.22)
ap.add_argument("--keep",type=float,default=0.12); ap.add_argument("--tempo",type=float,default=1.0)
a=ap.parse_args()
x,sr=sf.read(os.path.join(a.d,"voice.wav"),dtype="float32")
hop=int(0.01*sr); n=len(x)//hop
db=20*np.log10(np.sqrt(np.mean(x[:n*hop].reshape(n,hop)**2,1))+1e-9)
quiet=db<-45
# segmente liniștite
segs=[];i=0
while i<n:
    if quiet[i]:
        j=i
        while j<n and quiet[j]: j+=1
        if (j-i)*0.01>a.max: segs.append((i*hop,j*hop))
        i=j
    else: i+=1
# harta timp vechi -> nou
cuts=[];out=[];prev=0
for s,e in segs:
    keep=int(a.keep*sr); cs=s+keep//2; ce=e-keep//2
    out.append(x[prev:cs]); cuts.append((cs/sr,ce/sr)); prev=ce
out.append(x[prev:]); y=np.concatenate(out)
def m(t):
    d=0
    for cs,ce in cuts:
        if t>=ce: d+=ce-cs
        elif t>cs: return cs-d
    return t-d
tm=json.load(open(os.path.join(a.d,"timings.json"))); ws=json.load(open(os.path.join(a.d,"words.json")))
for s in tm["shots"]: s["start"]=round(m(s["start"])/a.tempo,3); s["end"]=round(m(s["end"])/a.tempo,3)
for w in ws: w["start"]=round(m(w["start"])/a.tempo,3); w["end"]=round(m(w["end"])/a.tempo,3)
tmp=os.path.join(a.d,"_tight.wav"); sf.write(tmp,y,sr,subtype="PCM_24")
out=os.path.join(a.d,"voice_tight.wav")
subprocess.run(["ffmpeg","-y","-v","error","-i",tmp,"-af",f"atempo={a.tempo}","-c:a","pcm_s24le",out],check=True); os.remove(tmp)
tm["total"]=round(len(y)/sr/a.tempo,3)
json.dump(tm,open(os.path.join(a.d,"timings_tight.json"),"w"),indent=1,ensure_ascii=False)
json.dump(ws,open(os.path.join(a.d,"words_tight.json"),"w"),indent=1,ensure_ascii=False)
print(f"pauze scurtate: {len(cuts)}, durata {len(x)/sr:.2f}s -> {tm['total']:.2f}s")
for s in tm["shots"]: print(s["shot"],s["start"],s["end"])
