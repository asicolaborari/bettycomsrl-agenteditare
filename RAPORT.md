# RAPORT – Betty-Com, TikTok animat (v3: stil Mr. Loophole + Urâta și produsele în 3D Blender)

Data: 19.12.2026. Format: 9:16, 1080×1920, 30 fps, 43,0 s. Voce ElevenLabs `YGio8qoAkHsJOADE3EtZ` (eleven_v3, cu tag-uri de emoție, ca la finance).
v1 (Blender 3D) a fost respinsă de om: „pare totul extrem de cheap”. v2 copiază ce face să meargă stilul finance: vector flat cu contur gros, fundal cu oraș noaptea, carduri închise cu chenar auriu și cifre aurii strălucitoare, progress tracker pe capitole (1992 → FABRICA → REGULA), ștampile, subtitrare cu cuvântul curent în galben, element nou la fiecare 1–3 s, pe cuvânt.

## Puncte din registrul de greșeli care se aplică (Pasul 0)
| # | Punct din registru | Cum l-am verificat | Stare |
|---|---|---|---|
| 1 | VO fără pauze moarte; textul nu apare înaintea vocii | `tools/pauze.py --tempo 1.12 --max 0.25`: 47,1 → 40,6 s; subtitrarea pe timpii ElevenLabs (alignment) | ✅ |
| 2 | Bâlbe / cuvinte dublate | TTS; transcris cu faster-whisper după strângere, textul se citește cap-coadă | ✅ |
| 3 | Diacritice corecte | Anton + Montserrat cu `latin-ext`; ș ț ă â î verificate pe cadre („GALAȚI”, „URÂTĂ”, „ÎNFIINȚATĂ”) | ✅ |
| 4 | Grafica intră pe cuvânt, nu înainte | toate elementele sunt legate de cuvinte în `Betty.tsx` (`at('cuvânt')`): „60+” pe „șaizeci”, produsele pe numele lor, cartea pe „regulă”, secara/cartofii pe cuvinte, ștampilele pe „Urâtă”/„nu” | ✅ |
| 5 | Fără subtitrare peste grafică | subtitrarea se oprește la CTA (39,0 s), unde vocea e scrisă mare: „FABRICA E ÎN GALAȚI” | ✅ |
| 6 | Card de contact: ease in/out, fără bounce/rotiri necerute | cardul CTA și rândurile intră pe `eio` (bezier .45,0,.2,1), fără overshoot | ✅ |
| 7 | Elementul nou intră după ce iese cel vechi | ferestre de vizibilitate cu ieșire (`vis(a,b)`), maxim 2 carduri sus | ✅ |
| 8 | Primul cadru verificat | cadrul 0 e plin (personaj + oraș), nu pornește din gol; foaie de contact la 1,5 s pe tot clipul | ✅ |
| 9 | Poarta de imagine | `poarta_imagine.py`: 0 cadre negre; 2 candidați „rătăcit” la 39,93/39,97 = cardul CTA în mișcare (verificat cadru cu cadru, nu e frame rătăcit) | ✅ |
| 10 | Versiunea în numele exportului | `video/out/variante/betty_<melodie>.mp4` (v2) | ✅ |
| 11 | Muzica: sub voce, dar audibilă | ~15 dB sub voce (RMS activ), +7 dB după ultima frază, fade-out 0,9 s; master -14,9 LUFS, vârf -1,1…-1,3 dBFS | ✅ (de ales melodia) |
| 12 | Afirmații verificate | faptele doar de pe bettycom.ro (`SCRIPT.md`); adresa fabricii: site-ul spune doar „punct de lucru Str. Lemnari 9” | ⚠️ de confirmat |
| 13 | Răspuns doar în română | da | ✅ |

## v3 (corectura omului: „fă-o mai veselă, mai mișto, 3D, joacă-te cu Blender, lumini, cameră”)
- Urâta refăcută 3D în Blender: crustă cu relief și luciu, ochi mari lucioși, zâmbet deschis, bonetă de brutar, mănuși, adidași roșii; lumini: cheie caldă, umplere rece, contur auriu + rece, sus; cameră 72 mm ușor de jos.
- Animată pe aceeași cronologie ca clipul (`video/src/timeline.ts` → `blender/puppet_frames.json`): poze, gură pe energia vocii, clipit, sprâncene, privire.
- Produsele (pâine, cozonac, amandină, ecler, savarină, cartof) în 3D, pe bandă și în grilă.

## Corecturi după v3
- 0:11 (deschiderea Betty-Com): magazin mare în zona sigură TikTok, raze, scântei, „DESCHIS”, Urâta cu mâinile sus, un singur card.
- Stilul textelor și fundalul (omul: „nu e potrivit stilului nostru”): fundal galben cu iconițe de pâine în mișcare (`video/src/Background.tsx`); cardurile, chipurile, tracker-ul și citatul devin „sticker”: alb, contur gros #1b2030, umbră plină, etichete roșii; textele de pe galben albe cu contur. Poarta de imagine: 0 candidați.
- Tranziții (omul: „la 0:16 se face tranziția prea brusc, fundalul se schimbă” și „la 0:29 dispare banda prea brusc”): fundalul iese de sub cameră și e identic pe tot clipul (fără zoom resetat la capitol, fără „pop” pe iconițe); camera face un push lent continuu; Urâta alunecă spre centru la capitolul 2 în loc să sară; banda iese spre stânga cu produsele (0,85 s, ease) și apoi se stinge. Regula generală: nimic din fundal nu se schimbă la capitol, iar orice element care pleacă iese animat, niciodată tăiat dintr-un cadru în altul. Poarta de imagine: OK.
- 0:03 (omul: „în loc să pui o randare în Blender, pune o imagine de pe site cu pâinea”): pâinea misterioasă e acum poza reală a produsului „Betty cea Urâtă” de pe bettycom.ro (`video/public/assets/urata_produs.jpg`), într-un card sticker; întunecată și blurată cu „?” până la nume, apoi dezvăluită. Decupajul pe transparent a ieșit murdar (punga albă pe fundal alb), de aceea poza stă în card alb. Regula: produsul real al clientului se arată cu poza lui de pe site, nu cu o randare.
- Produsele enumerate (omul: „și la restul produselor pe care le-ai enumerat faci la fel”): pâine (Pâinea Smarandei), cozonac, amandină, ecler, savarină sunt acum pozele reale de pe bettycom.ro (`video/public/assets/prod_*.jpg`, decupate pătrat), în carduri sticker, grid 3 sus + 2 jos ca să nu se suprapună și să nu acopere capul Urâtei. Pe bandă au rămas produsele 3D (mici, în mișcare).

## Ce n-am putut verifica
- Intonația vocii cu tag-uri de emoție (o pot doar transcrie) – trebuie ascultată.
- Dacă Lemnari 9 e chiar fabrica.
