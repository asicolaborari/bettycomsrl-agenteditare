# RAPORT – Betty-Com, TikTok animat 3D (v1)

Data: 19.12.2026. Format: 9:16, 1080×1920, 30 fps, ~42,6 s. Voce ElevenLabs `YGio8qoAkHsJOADE3EtZ` (eleven_v3).

## Puncte din registrul de greșeli care se aplică (Pasul 0)
Clipul e o animație generată, nu o filmare, deci punctele despre lavaliere, camere, LUT, multicam și Premiere nu se aplică. Se aplică:

| # | Punct din registru | Cum l-am verificat | Stare |
|---|---|---|---|
| 1 | VO fără pauze moarte; textul nu apare înaintea vocii (14.12, insert Certcar) | `tools/pauze.py`: 6 pauze > 0,22 s scurtate la 0,12 s; subtitrarea pornește pe timpii cuvintelor ElevenLabs (alignment), nu pe Whisper | ✅ |
| 2 | Bâlbe / cuvinte dublate | vocea e TTS; transcrisă cu faster-whisper după strângere: textul se citește cap-coadă, fără repetiții | ✅ |
| 3 | Diacritice corecte („Certcar”, „Ciuk” – aici: Galați, Urâtă, Betty-Com) | font testat randat (Arial Black / Verdana Bold au ș ț ă â î; Arial Rounded și Arial Unicode NU au ț – scoase) | ✅ |
| 4 | Grafica intră pe cuvânt, nu înainte (07.12 YU7) | eticheta „BETTY CEA URÂTĂ” pe „Betty” (3,11 s), firma „BETTY-COM” pe 10,06 s, „60+” pe „șaizeci” (19,83 s), produsele pe numele lor, cartea pe „regulă”, secara/cartofii pe cuvinte | ✅ |
| 5 | Fără subtitrare peste grafică (10.12 MobilFox) | subtitrarea se oprește la 38,95 s, când intră „GALAȚI” și cardul | ✅ |
| 6 | Animații: ease in/out + motion blur, fără rotiri/bounce necerute (14.12 card QR) | cardul intră pe ease in/out, rânduri decalate, fără rotații; motion blur EEVEE (shutter 0,5) | ✅ |
| 7 | Elementul nou intră după ce iese cel vechi (11.12 bon) | cardul intră după cadrul cu fabrica (tăietură la 39,75 s) | ✅ |
| 8 | Prima cadre verificate, nu doar cele „cu tot textul” (14.12 logo certcar) | foile de contact `render/contact1-3.png` includ cadrul 2 și intrările | ✅ |
| 9 | Poarta de imagine: 0 cadre negre, 0 frame-uri rătăcite | de rulat pe export (vezi mai jos) | ⏳ |
| 10 | Versiunea în numele fiecărui export | `export/bettycom_v1_*.mp4` | ✅ |
| 11 | Muzica: nivel sub voce, nu pat inaudibil | muzica la ~-20 dB sub voce, crește după ultima frază; master -14 LUFS, TP -1 | ⏳ după alegerea melodiei |
| 12 | Afirmații verificate înainte (24.11) | faptele vin doar de pe bettycom.ro (vezi `SCRIPT.md`); adresa fabricii nu e spusă explicit pe site (am pus punctul de lucru, Lemnari 9) | ⚠️ de confirmat |
| 13 | Răspuns doar în română | da | ✅ |

## Ce n-am putut verifica
- N-am ascultat eu vocea (o pot doar transcrie); intonația trebuie ascultată de om.
- Dacă Lemnari 9 e chiar fabrica (site-ul spune doar „punct de lucru”).
