"""
assemble.py - montajul final: cadrele din Blender + voce + SFX + muzică + subtitrare.

  python tools/assemble.py --music music/1_xxx.mp3 [--offset 0] [--out export/bettycom_v1_m1.mp4]
  python tools/assemble.py --no-music --out export/bettycom_v1_fara_muzica.mp4

Subtitrare: 1–3 cuvinte, Arial Black alb cu contur, MAJUSCULE, la ~62% din înălțime;
se oprește când intră graficul final (GALAȚI + cardul), ca să nu stea peste grafică.
"""
import argparse, json, os, re, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FF = "/Users/stef10/.venvs/muze/lib/python3.9/site-packages/imageio_ffmpeg/binaries/ffmpeg-macos-aarch64-v7.1"
FPS = 30
CAPTION_END = 38.95  # de aici intră „GALAȚI” și apoi cardul: fără subtitrare peste grafică

ap = argparse.ArgumentParser()
ap.add_argument("--music")
ap.add_argument("--no-music", action="store_true")
ap.add_argument("--offset", type=float, default=0.0, help="de unde pornește melodia (s)")
ap.add_argument("--out", required=True)
ap.add_argument("--frames", default="render/frames/f%04d.png")
a = ap.parse_args()
os.chdir(ROOT)
os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)

words = json.load(open("audio/words_tight.json"))
total = json.load(open("audio/timings_tight.json"))["total"]
n_frames = len([f for f in os.listdir("render/frames") if f.endswith(".png")])
dur = n_frames / FPS

# ------------------------------------------------ subtitrarea
DISPLAY = {"o mie nouă sute nouăzeci și doi": "1992", "șaizeci": "60"}


def clean(w):
    w = w.replace("„", "").replace("”", "").replace("...", "")
    return re.sub(r"[.,:;]+$", "", w)


toks = []
i = 0
while i < len(words):
    seq = " ".join(clean(words[j]["word"]).lower() for j in range(i, min(i + 6, len(words))))
    hit = None
    for k, v in DISPLAY.items():
        if seq.startswith(k):
            hit = (k, v)
            break
    if hit:
        n = len(hit[0].split())
        toks.append({"text": hit[1], "start": words[i]["start"], "end": words[i + n - 1]["end"],
                     "brk": True})
        i += n
        continue
    w = words[i]
    toks.append({"text": clean(w["word"]), "start": w["start"], "end": w["end"],
                 "brk": bool(re.search(r"[.,?:!”]$", w["word"]))})
    i += 1

groups, cur = [], []
for t in toks:
    cur.append(t)
    if t["brk"] or len(cur) == 3 or (cur[-1]["end"] - cur[0]["start"]) > 1.1:
        groups.append(cur); cur = []
if cur:
    groups.append(cur)


def ts(s):
    h = int(s // 3600); m = int(s % 3600 // 60); sec = s % 60
    return f"{h}:{m:02d}:{sec:05.2f}"


ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "",
       "[V4+ Styles]",
       "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
       "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, "
       "MarginR, MarginV, Encoding",
       "Style: Cap,Arial Black,92,&H00FFFFFF,&H00FFFFFF,&H00101010,&H64000000,1,0,0,0,100,100,0,0,1,9,4,5,60,60,0,1",
       "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
for gi, g in enumerate(groups):
    st = g[0]["start"]
    if st >= CAPTION_END:
        break
    nxt = groups[gi + 1][0]["start"] if gi + 1 < len(groups) else g[-1]["end"] + 0.3
    en = min(nxt, CAPTION_END, max(g[-1]["end"] + 0.15, st + 0.35))
    txt = " ".join(t["text"] for t in g).upper()
    # cuvântul cu „?” iese în galben
    txt = re.sub(r"(\S+\?)", r"{\\c&H00C8FF&}\1{\\c&HFFFFFF&}", txt)
    ass.append(f"Dialogue: 0,{ts(st)},{ts(en)},Cap,,0,0,0,,{{\\pos(540,1190)\\fscx112\\fscy112"
               f"\\t(0,90,\\fscx100\\fscy100)}}{txt}")
open("render/captions.ass", "w").write("\n".join(ass) + "\n")

# ------------------------------------------------ SFX pe evenimente (secunde, fișier, volum dB)
SFX = [
    (0.05, "whoosh", -14), (3.11, "pop", -10), (4.66, "pop", -12),
    (6.5, "whoosh", -14), (6.65, "page", -12), (7.05, "page", -13), (7.45, "page", -12), (7.85, "page", -13),
    (8.3, "chime", -16), (9.25, "whoosh", -15), (10.06, "pop", -10), (10.1, "chime", -18),
    (15.55, "pop", -11), (16.1, "whoosh", -14), (16.2, "switch", -10),
    (18.6, "whoosh", -15), (19.83, "pop", -9), (21.47, "pop", -12), (21.99, "pop", -12), (22.72, "pop", -12),
    (23.51, "pop", -12), (24.15, "pop", -12), (25.0, "whoosh", -15), (26.3, "book", -8), (27.8, "pop", -12),
    (28.36, "whoosh", -14), (28.6, "page", -11), (30.4, "whoosh", -15), (31.55, "whoosh", -15),
    (32.95, "whoosh", -15), (34.13, "pop", -12), (34.95, "pop", -12), (35.92, "chime", -15),
    (38.2, "whoosh", -13), (38.85, "pop", -9), (39.75, "whoosh", -12), (40.3, "chime", -13),
]

inputs = ["-framerate", str(FPS), "-i", a.frames, "-i", "audio/voice_tight.wav"]
fc = []
mix = ["[1:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=1.0[v]"]
labels = ["[v]"]
idx = 2
for k, (t, name, db) in enumerate(SFX):
    inputs += ["-i", f"sfx/{name}.wav"]
    d = int(t * 1000)
    mix.append(f"[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={db}dB,adelay={d}|{d}[s{k}]")
    labels.append(f"[s{k}]")
    idx += 1
if a.music and not a.no_music:
    inputs += ["-ss", str(a.offset), "-i", a.music]
    # sub voce încet (~-21 dB față de voce), crește după ultima frază, fade la final
    vend = total
    vol = (f"volume='if(lt(t,{vend:.2f}),0.10,0.10+0.16*min(1,(t-{vend:.2f})/0.6))':eval=frame")
    mix.append(f"[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{dur:.3f},"
               f"{vol},afade=t=in:d=0.15,afade=t=out:st={dur - 0.9:.3f}:d=0.9[m]")
    labels.append("[m]")
mix.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=longest,atrim=0:{dur:.3f},"
           "loudnorm=I=-14:TP=-1.0:LRA=11[aout]")
vf = "[0:v]subtitles=render/captions.ass,format=yuv420p[vout]"
cmd = [FF, "-y", "-v", "error", *inputs, "-filter_complex", ";".join(mix + [vf]),
       "-map", "[vout]", "-map", "[aout]", "-c:v", "libx264", "-preset", "slow", "-crf", "17",
       "-profile:v", "high", "-r", str(FPS), "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
       "-movflags", "+faststart", "-t", f"{dur:.3f}", a.out]
subprocess.run(cmd, check=True)
print("OK", a.out, f"{dur:.2f}s", len(groups), "subtitrări")
