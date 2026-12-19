# Betty-Com – TikTok animat 3D (agent editare)

Poveste de ~42 s despre BETTY-COM S.R.L. (Galați), cu marioneta-pâine „Urâta”, decoruri 3D din Blender, voce ElevenLabs, SFX și muzică Epidemic Sound.

| Folder | Ce e |
|---|---|
| `SCRIPT.md` | scriptul, faptele folosite (doar de pe bettycom.ro) |
| `RAPORT.md` | verificările din registrul de greșeli |
| `voice_lines.txt` | replicile pentru voce |
| `audio/` | vocea brută (`voice.wav`), strânsă (`voice_tight.wav`), timpi pe cuvânt, energia pentru gură |
| `blender/build.py` | construiește toată scena (`bettycom.blend`): marioneta, decorurile, camerele |
| `blender/render_all.py` | randează cadrele în `render/frames/` |
| `tools/` | `tts_eleven.py` (voce), `pauze.py` (scurtează pauze), `assemble.py` (montaj final) |
| `sfx/`, `music/` | efecte și variantele de muzică (Epidemic Sound) |
| `export/` | clipurile finale |

## Refacere de la zero
```
python tools/tts_eleven.py voice_lines.txt audio          # cere .env cu ELEVENLABS_API_KEY / ELEVENLABS_VOICE_ID
python tools/pauze.py audio --tempo 1.12
Blender -b --factory-startup --python blender/build.py
Blender -b blender/bettycom.blend --python blender/render_all.py -- 32
python tools/assemble.py --music music/<melodie>.mp3 --out export/bettycom_v1.mp4
```
`.env` nu se urcă pe GitHub.
