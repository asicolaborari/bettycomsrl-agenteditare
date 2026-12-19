"""Pune fiecare melodie candidat sub video-ul randat (voce + SFX) și scoate câte o variantă de aprobat.
Muzica: începe de unde piesa e deja plină (sare intro-ul liniștit), stă cu ~15 dB sub voce,
crește după ultima frază (CTA), fade-out la final; master loudnorm -14 LUFS / -1 dBTP.

  python tools/mix_variante.py video/out/betty_fara_muzica.mp4 music/ video/out/variante --sub 15
"""
import argparse, glob, json, os, subprocess
import numpy as np

FF = "/opt/homebrew/bin/ffmpeg"
SR = 44100
ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("music_dir"); ap.add_argument("out")
ap.add_argument("--sub", type=float, default=15.0, help="dB sub voce")
ap.add_argument("--voice_end", type=float, default=None)
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)

def pcm(path, ss=0.0, t=None):
    cmd = [FF, "-v", "error", "-ss", str(ss), "-i", path] + (["-t", str(t)] if t else []) + ["-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32)

def rms_active(x):
    fr = x[: len(x) // 4410 * 4410].reshape(-1, 4410)
    r = np.sqrt((fr ** 2).mean(1))
    r = r[r > 0.01]
    return float(np.sqrt((r ** 2).mean())) if len(r) else 1e-4

vid = pcm(a.video)
dur = len(vid) / SR
words = json.load(open(os.path.join(os.path.dirname(__file__), "..", "audio", "words_tight.json")))
vend = a.voice_end or words[-1]["end"]
v_rms = rms_active(vid[: int(vend * SR)])
for mp in sorted(glob.glob(os.path.join(a.music_dir, "*.mp3"))):
    m = pcm(mp, 0, 40)
    fr = np.sqrt((m[: len(m) // 4410 * 4410].reshape(-1, 4410) ** 2).mean(1))
    full = np.where(fr > 0.6 * np.percentile(fr, 90))[0]
    start = max(0.0, full[0] * 0.1 - 0.05) if len(full) else 0.0
    mm = pcm(mp, start, dur + 1)
    gain_db = 20 * np.log10(v_rms / rms_active(mm)) - a.sub
    g = 10 ** (gain_db / 20)
    name = os.path.splitext(os.path.basename(mp))[0]
    out = os.path.join(a.out, f"betty_{name}.mp4")
    # volum: g sub voce, +7 dB după CTA, fade-out 0.9 s la final
    vol = f"volume='{g:.4f}*if(lt(t,{vend:.2f}),1,1+1.24*min(1,(t-{vend:.2f})/0.6))':eval=frame"
    flt = (f"[1:a]atrim=0:{dur:.3f},asetpts=PTS-STARTPTS,{vol},afade=t=in:d=0.15,afade=t=out:st={dur-0.9:.3f}:d=0.9[m];"
           f"[0:a][m]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.87:level=false[a]")
    subprocess.run([FF, "-v", "error", "-y", "-i", a.video, "-ss", f"{start:.2f}", "-i", mp, "-filter_complex", flt,
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", out], check=True)
    print(f"{name}: start {start:.1f}s, gain {gain_db:+.1f} dB -> {out}")
