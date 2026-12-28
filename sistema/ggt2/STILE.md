# Shorts Il Bel Paese — stile GeoGlobeTales v2 (motore ggt2)

Scelto da Khadim il 18/12/2026 ("Usa questo stile nei prossimi video") dopo la prova sul Marsili
(esempio completo: `esempio/marsili.json`). Vale per TUTTI gli Shorts da questa data e prende il posto
dello stile di `geo_video.py` per gli Shorts. I video lunghi restano come sono.

## Come si fa uno Short (in ordine)
1. `bash sistema/ggt2/setup.sh` (una volta per container; scarica mapcast, la patch, MapLibre, Chromium, effetti sonori).
2. Copione e voce come sempre (voce: dal 22/12/2026 Tiziana di Lumenon, `python3 sistema/voce.py`, Khadim: "Usa lumenon voce di Tiziana").
   Unisci le voci delle scene in un solo `voce.wav` (ffmpeg concat) — il motore lavora su un'unica traccia.
3. Tempi delle parole: `python3 sistema/ggt2/parole.py voce.wav lavoro --scene audio testi.txt` scrive `lavoro/words.json`
   e stampa ogni parola con il suo secondo (serve per scrivere lo storyboard; `finish.py` lo riusa per i sottotitoli).
   `testi.txt` = il campo "text" di ogni scena, una riga per scena, nello stesso ordine dei file `audio/s001.mp3...`.
   Prova prima Whisper; se il modello non si scarica (rete chiusa) calcola i tempi dai file delle scene: le parole
   sono quelle del copione, quindi anche i sottotitoli escono scritti giusti.
4. Scrivi `storyboard.json` (formato sotto), con ogni elemento che entra SULLA PAROLA che lo nomina.
5. Anteprima: `node sistema/ggt2/render_map.mjs storyboard.json lavoro --still 1,5,9,...` → guarda i fotogrammi con Read.
   Per il 3D: `node sistema/ggt2/terrain3d.mjs storyboard.json lavoro <id> --still 0,4`.
6. Video: `bash sistema/ggt2/build.sh storyboard.json voce.wav uscita.mp4 lavoro`.
   Tempi su 2 core: mappe ~40 s per 7 s di video; 3D ~9 s a fotogramma (a 15 fps: ~2,5 min per secondo di 3D).
7. Controlli: 1080×1920, durata giusta, -14 LUFS, contact sheet di 8 fotogrammi.

## La ricetta (cosa rende lo Short "GeoGlobeTales")
- **Una camera che non si ferma**: si parte dal globo che gira (`globe`) e si scende sul luogo; poi una parte `map`
  con `cam` a più tappe che zooma senza stacchi (prima tappa `"prev"` = continua dal globo).
- **Satellite smorzato blu petrolio** e Paese principale **arancione tratteggiato con bordo luminoso** (automatico).
- **Un elemento nuovo ogni 1,5–2,5 s**, sempre sulla parola: lente (`lens`) sul luogo, linee con km (`line`),
  riquadri scuri coi numeri (`box`), scritte grandi bianche (`title`), nomi (`name`), bandiere adesivo (`flag`),
  ellisse in km veri (`ellipse`), segnaposto (`pin` con icona volcano/city/mountain/dot), onde (`sonar`).
- **Almeno una parte "wow"** quando l'argomento lo permette:
  - `terrain3d` con `mode: "rel"` = fondale/rilievo senza acqua (vulcani sottomarini, fosse, montagne, laghi spariti);
  - `terrain3d` con `mode: "sat"` = volo inclinato 3D sul satellite (isole, montagne, valli, coste);
  - massimo 1–2 riprese 3D per Short (sono lente da renderizzare).
- **Una scenetta a cartoni** per la storia/le persone (`cartoon`): un'illustrazione 9:16 generata con Canva
  (`generate-image`, poi una pagina Mobile Video con l'immagine e `export-design` PNG 1080×1920 per averla a piena risoluzione),
  stile: personaggi chibi con teste grandi, contorni puliti, colori caldi, niente testo nell'immagine.
  Sopra, 1–2 battute (`say`) bianche in grassetto con la parola chiave in giallo (`hl`). Mai persone reali riconoscibili.
- **Mappa antica** (`paper`, mare azzurro) per le date storiche, con testo `ink` serif.
- **Sottotitoli** piccoli bianchi al centro in basso (y≈1380), 2–3 parole: automatici. Niente altro sotto il 70% dell'altezza.
- **Effetti sonori VERI** (libreria vidIQ in `sfx/`, mappa in `sfx.json`): partono da soli su ogni elemento e ogni
  cambio di parte (~50–60 al minuto); voce a -14 LUFS, effetti a -24 (10 dB sotto). Niente musica.
  `"impact": true` su un numero importante = colpo basso. `"sfx": false` toglie l'effetto a un elemento.
  MAI effetti sintetizzati col codice (Khadim, 18/12/2026: "I sound effects sono scadenti").

## Formato dello storyboard
```json
{"titolo": "...", "lingua": "it", "captions": true, "subs_fix": {"parola sbagliata": "giusta"},
 "parts": [ {"id": "A", "type": "globe|map|paper|terrain3d|cartoon", "dur": secondi, ...} ]}
```
Le durate delle parti in fila danno la durata del video: devono sommare alla durata della voce.
I tempi `t`/`t1` degli elementi sono secondi del VIDEO INTERO (gli stessi di `words.json`).

- `globe`: `highlights` (es. `[{"country": "Italy", "label": "Italia", "labelAnim": "pop"}]`), `fill` 0.5–0.7, `fill_at` (s locali).
- `map`: `highlights` (`"Italy"`, oppure `{"country": "France", "color": "blue"}`, `{"region": ...}`), `basemap` (default satellite),
  `cam`: `[[t_locale, [ovest, sud, est, nord]], ...]` oppure `"prev"`.
- `paper`: come `map` ma mappa antica.
- `terrain3d`: `mode` `rel`/`sat`, `exag` (rel 3–4, sat 1.5–2), `fps` 15, `keys`: `[{t, center:[lon,lat], zoom, pitch, bearing}]`
  (pitch fino a ~62, oltre si vede il bordo delle tessere). Elementi solo a coordinate schermo (`xy`).
- `cartoon`: `image` (file accanto allo storyboard, 1080×1920), `zoom_to` [x,y] 0–1, `zoom` 0.08; elementi `say`.

Elementi (campi comuni: `t`, `t1` facoltativo, posizione `at: [lon, lat]` con `dx`/`dy` in px oppure `xy: [x, y]`):
`title {text, y, size}` · `box {text, color dark|red|blue|green|orange, size}` · `name {text, size, italic}` ·
`pin {icon, r, pulse}` · `lens {label, side 1|-1, r}` · `flag {code ISO2, w, rot}` · `line {from, to, label, label_t, ldx, ldy, dur}` ·
`ellipse {len_km, wid_km, rot}` · `path {pts: [[lon,lat],...], dur, color, width}` (fiume o percorso vero, disegnato man mano; per l'effetto sonoro metti `"sfx": "line"`; per una regione o un'isola usa il contorno chiuso con `fill` "#E8833A" e `fill_a` 0.45: si riempie a linea finita) · `sonar {r}` · `dim {a}` · `ink {text, size, weight}` (carta) · `glow` · `say {text, hl}` (cartoon).
Per far muovere una forma: tanti `path` in fila (15 al secondo, `dur` 0.01, `sfx` false) con `"nofade": 1` (esempio: isola di Posta Fibreno, 29/12/2026).
Coordinate SEMPRE da Wikipedia/GeoNames, mai a memoria (per i fiumi: Natural Earth `ne_10m_rivers_lake_centerlines.geojson` da raw.githubusercontent.com/nvkelso/natural-earth-vector; attenzione, lì il tratto finale della Drava si chiama "Mur");
per i laghi piccoli usa `highlights: [{"country": "Italy", "opacity": 0.1}]`, altrimenti l'arancione copre l'acqua; controlla nell'anteprima che i punti cadano giusti.

## Dove funziona senza rete (ambiente automatico)
`setup.sh` prende dall'archivio GitHub il-bel-paese-media le mappe già scaricate (`cache/`): satellite mondo fino a
zoom 5 (il globo), Europa e Mediterraneo (lon -15…45, lat 25…62) fino a zoom 8, Italia e dintorni (lon 5…21, lat 35…48)
fino a zoom 10; rilievo e fondali per il 3D `rel` in Europa-Mediterraneo (zoom ≤7) e Italia (zoom ≤9); bandiere in `flags/`.
- Se il luogo è in Italia o vicino: zoom liberi fino al livello provincia (box di almeno ~0,6° di lato).
- Fuori da queste zone, o per zoom da città, servono i siti delle mappe: se sono bloccati, tieni la camera larga
  (box di almeno ~6° di lato) dentro l'area Europa-Mediterraneo, oppure scegli un altro argomento.
- 3D `sat` (volo inclinato sulle foto satellitari) solo se la rete è aperta; il 3D `rel` (fondali, rilievo) funziona sempre
  in Italia e nei mari intorno. L'illustrazione Canva serve la rete verso Canva: se non si scarica, niente cartoon.
- Per aggiungere zone: `node sistema/ggt2/prefetch.mjs` (dove la rete è aperta) e copia `~/.cache/mapcast` e `cache3d`
  in il-bel-paese-media/cache/.

## Fonti e crediti (nella descrizione, mai sul video)
Mappe: NASA Blue Marble, Sentinel-2 cloudless 2016 (EOX, CC BY 4.0), Natural Earth; rilievo e fondali: AWS Terrain Tiles
(Mapzen, dati SRTM/ETOPO/GMTED); motore mapcast (21prnv, MIT) e MapLibre; bandiere flagcdn; effetti sonori libreria vidIQ;
illustrazioni generate con Canva AI. `part_<id>.credits.txt` nel lavoro elenca le fonti delle mappe usate.
