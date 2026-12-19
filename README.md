# Betty-Com – TikTok animat (agent editare)

Poveste de ~43 s despre BETTY-COM S.R.L. (Galați), în stilul reels-urilor Mr. Loophole (skill finance): vector flat, carduri aurii, progress tracker pe capitole, marioneta-pâine „Urâta”, subtitrare cu cuvântul curent în galben, voce ElevenLabs, SFX și muzică Epidemic Sound.

**v2 (Remotion, 2D)** înlocuiește v1 (Blender 3D, respinsă: „pare cheap”). Ce e în `blender/` rămâne doar ca istoric.

| Folder | Ce e |
|---|---|
| `SCRIPT.md` | scriptul, faptele folosite (doar de pe bettycom.ro) |
| `RAPORT.md` | verificările din registrul de greșeli |
| `voice_lines.txt` | replicile pentru voce, cu tag-uri de emoție eleven_v3 |
| `audio/` | vocea brută, strânsă (`voice_tight.wav`), timpi pe cuvânt (`audio_v1/` = vocea veche, fără emoții) |
| `video/` | proiectul Remotion: `src/Betty.tsx` (compoziția, timeline pe cuvinte), `src/Puppet.tsx` (marioneta), `src/Props.tsx` (ilustrațiile) |
| `tools/` | `tts_eleven.py` (voce), `pauze.py` (pauze + tempo), `mix_variante.py` (muzica sub video) |
| `music/LISTA.md` | ID-urile Epidemic ale melodiilor și SFX-urilor (fișierele nu se urcă: licență) |

## Refacere de la zero
```
python tools/tts_eleven.py voice_lines.txt audio          # cere .env cu ELEVENLABS_API_KEY / ELEVENLABS_VOICE_ID
python tools/pauze.py audio --tempo 1.12 --max 0.25 --keep 0.14
# exportă words/env în video/src și vocea în video/public/audio/voice.wav (vezi RAPORT), SFX în video/public/sfx/
cd video && npm install && npx remotion render src/index.ts Betty out/betty_fara_muzica.mp4 --crf=17
cd .. && python tools/mix_variante.py video/out/betty_fara_muzica.mp4 music/ video/out/variante
```
`.env` nu se urcă pe GitHub.
