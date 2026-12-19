"""
tts_eleven.py - vocea ElevenLabs pe replici, cu timpi pe cuvânt.

  python tools/tts_eleven.py voice_lines.txt audio [--gap 0.18]

voice_lines.txt: „SHOT | text”. Cheia și vocea din .env (ELEVENLABS_API_KEY, ELEVENLABS_VOICE_ID).
Ieșire: audio/voice.wav, audio/timings.json ({"shots":[{shot,text,start,end}]}),
        audio/words.json ([{word,start,end,shot}]), audio/raw/<SHOT>.mp3
"""
import argparse, base64, json, os, re, subprocess, urllib.request
import numpy as np
import soundfile as sf

ap = argparse.ArgumentParser()
ap.add_argument("lines"); ap.add_argument("out")
ap.add_argument("--gap", type=float, default=0.18)
ap.add_argument("--model", default="eleven_v3")
a = ap.parse_args()

env = dict(l.strip().split("=", 1) for l in open(".env") if "=" in l)
KEY, VOICE = env["ELEVENLABS_API_KEY"], env["ELEVENLABS_VOICE_ID"]
SR = 44100
os.makedirs(os.path.join(a.out, "raw"), exist_ok=True)


def tts(text):
    body = json.dumps({"text": text, "model_id": a.model,
                       "voice_settings": {"stability": 0.5, "similarity_boost": 0.8}}).encode()
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}/with-timestamps?output_format=mp3_44100_128",
        data=body, headers={"xi-api-key": KEY, "Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=180))


def decode(mp3):
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", mp3, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(pcm, dtype=np.float32).copy()


def words_from_alignment(al):
    chars, st, en = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    out, cur, s0 = [], "", None
    for c, s, e in zip(chars, st, en):
        if c.isspace():
            if cur:
                out.append([cur, s0, last_e]); cur = ""
            continue
        if not cur:
            s0 = s
        cur += c; last_e = e
    if cur:
        out.append([cur, s0, last_e])
    return out


chunks, shots, words, t = [], [], [], 0.0
for line in open(a.lines, encoding="utf-8"):
    if "|" not in line:
        continue
    shot, text = [x.strip() for x in line.split("|", 1)]
    r = tts(text)
    mp3 = os.path.join(a.out, "raw", f"{shot}.mp3")
    open(mp3, "wb").write(base64.b64decode(r["audio_base64"]))
    audio = decode(mp3)
    # taie liniștea de la capete (prag pe energie), păstrează 30 ms înainte și 120 ms după
    nz = np.where(np.abs(audio) > 0.006)[0]
    i0 = max(0, nz[0] - int(0.03 * SR)); i1 = min(len(audio), nz[-1] + int(0.12 * SR))
    off = i0 / SR
    audio = audio[i0:i1]
    dur = len(audio) / SR
    for w, s, e in words_from_alignment(r.get("normalized_alignment") or r["alignment"]):
        if re.sub(r"\W", "", w) and not re.match(r"^\[.*\]$", w):
            words.append({"word": w, "start": round(t + max(0, s - off), 3),
                          "end": round(t + min(dur, e - off), 3), "shot": shot})
    shots.append({"shot": shot, "text": re.sub(r"\[[^\]]*\]\s*", "", text), "start": round(t, 3), "end": round(t + dur, 3)})
    chunks += [audio, np.zeros(int(a.gap * SR), dtype=np.float32)]
    print(f"{shot} {dur:5.2f}s  {text}")
    t += dur + a.gap

sf.write(os.path.join(a.out, "voice.wav"), np.concatenate(chunks), SR, subtype="PCM_24")
json.dump({"total": round(t, 3), "shots": shots}, open(os.path.join(a.out, "timings.json"), "w"),
          indent=1, ensure_ascii=False)
json.dump(words, open(os.path.join(a.out, "words.json"), "w"), indent=1, ensure_ascii=False)
print(f"total {t:.2f}s")
