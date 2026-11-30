# Il Bel Paese — video lunghi automatici

Sistema che ogni giorno trova un argomento, scrive copione, titolo e descrizione, monta un video lungo 16:9 (mappe in stile Vsub + foto vere, voce Tiziana) e lo manda a Khadim in chat con SendUserFile, con file separati (mai zip: l'app non lo apre): video, 3 miniature e un file di testo con 3 titoli, descrizione, tag e commento fissato. **Khadim pubblica i video da solo: il sistema non pubblica mai.** I video NON vanno su GitHub (solo codice e memoria). Si migliora da solo con i numeri dei nostri video.

Parla con Khadim in italiano, breve e chiaro. Regola di Khadim: usa Python ogni volta che è possibile, senza perdere qualità.

## Regole fisse (nessun "miglioramento" può indebolirle)
- **Zero fatti inventati.** Ogni numero, data, classifica ha una fonte affidabile e datata (ISTAT, Eurostat, Banca d'Italia, ministeri, Wikipedia + una seconda fonte). Se un dato non è verificabile, non va nel video. La voce cita la fonte quando dà un numero ("secondo i dati ISTAT del 2024...").
- **Coordinate** di ogni luogo da Wikipedia/GeoNames, mai a memoria; nelle anteprime controlla che ogni pin cada nel punto giusto.
- **Foto vere** solo con licenza che permette l'uso commerciale (CC BY, CC BY-SA, CC0, pubblico dominio; mai NC o ND), autore nella descrizione (Khadim: niente crediti scritti sul video). Il motore scrive `<nome>_crediti.txt` accanto al video: copialo in fondo alla descrizione. Mai una foto di un altro luogo spacciata per quello citato. Guarda sempre la griglia prima di scegliere.
- **Brand (Bibbia del brand)**: slogan "L'Italia e il mondo, mappa per mappa"; voce "la guida di casa" (noi; tu nelle domande e in chiusura); circa 80% enciclopedica calma; parole MAI usate: tieniti forte, incredibile, shock, non ci crederai, assurdo, disastro, peggio di così, scandalo, guru, segreto che nessuno ti dice. Lessico: spostandoci, poco più in alto, sulla cartina, numeri alla mano, secondo i dati di, il nostro Paese, da Nord a Sud, una volta / oggi invece, provincia per provincia. Mai citare la flat tax per pensionati stranieri. Canale faceless: niente volti di presentatori o avatar.
- **Testo per la voce (campo `tts`)**: numeri, anni e ordinali in lettere; "Unesco" non tutto maiuscolo; niente domini ".it"; sigle scritte come si pronunciano; puntini di sospensione per le pause.
- **Chiave Lumenon** solo nella variabile d'ambiente `LUMENON_API_KEY`: mai in file, commit o messaggi.

## Il motore: `sistema/geo_video.py`
`python3 sistema/geo_video.py lavoro/DATA/storyboard.json lavoro/DATA/DATA_lungo.mp4 --audio lavoro/DATA/audio [--preview]`
Lo storyboard è un JSON con `"format": "16:9"`, `"crf": 21`, `"maxrate": "4500k"` (10–12 minuti ≈ 250–350 MB, sotto il limite di 400 MB per l'invio in chat; se serve abbassa maxrate), `geoms` e `scenes`. **Una scena = una frase o due della voce** (il suo audio è `sNNN.mp3`, generato da `voce.py`), quindi i tempi dentro la scena (`at`, `dur`, camera) sono in secondi dall'inizio della frase. Esempio completo: `esempi/campione/storyboard.json`.

Geometrie (`geoms`): `{"country": "Italy"}` (nomi Natural Earth), `{"country": "Switzerland"}` (confine preciso), `{"region": ["Lombardia"]}`, `{"province": ["Bergamo"]}`, `{"comune": ["Campione d'Italia"]}`, `{"admin1": {"admin": "France", "name": ["Corse"]}}`, `{"file": "x.geojson"}`.

Stili di scena (`style`):
- `satellite` — presente, panoramiche e zoom (Italia `blue`, Paese/regione vicini `red`, alpha 0.5).
- `street` — primi piani di città e percorsi (zoom 11–14).
- `vintage` — storia: mappa crema, `year` grande in alto (`{"at","text","y":170,"size":130}`).
- `photo` — foto vera: `photo` (percorso), `motion` in/out/left/right, `focus` [x,y], `tag` (cartellino col nome), `credit` ("Foto: Autore / Wikimedia Commons, licenza"). Flash bianco automatico. Montaggio veloce: `photos` [{photo, tag, focus, motion, credit}, ...] al posto di `photo` (foto a intervalli uguali, flash e whoosh a ogni taglio).

Elementi (tempi relativi alla scena): `camera` [[t, lon, lat, zoom, durata]], `fills` [{geom,color,at,until,alpha}], `dots`, `rings` (pulse), `labels` [{at,text,lonlat|xy,size,dx,dy,tag,bg,serif,color}], `icons` (emoji: 📍🚗🪙🏰⛪🏔️ …, `lonlat`|`xy`, `follow` di un percorso), `routes` [{id,at,dur,pts,sound:"car"}], `sfx` [[t,"coin"|"boom"|"ding"|"tick"|"page"|"riser",db]], `chapter` + `chapter_sub` (cartello di capitolo, es. "Posizione 10" / "Bergamo").
Colori: blue, red, terra, orange, tan, yellow, green.

Regole di montaggio: camera sempre in movimento; una foto vera ogni 3–5 scene (di più nelle parti "Info sul luogo"); capitolo a ogni nuova posizione della classifica; effetti sonori automatici su ogni etichetta/icona/movimento (circa 45–55 al minuto, come GeoGlobeTales); niente sottotitoli; etichette corte; bottom dello schermo libero. Zoom tipici: Europa 4.6, Italia 5.8, regione 7–8, provincia 8.5–9.5, città 11–13.

Strumenti: `foto_commons.py "query" cartella N` (foto + crediti + griglia.jpg numerata), `voce.py storyboard cartella_audio`, `idee.py --archivio sistema/archivio.json`, `statistiche.py sistema/archivio.json`, `miniatura.py video.mp4 cartella --testo "2-3 parole" [--sopra X] [--t sec] [--foto originale.jpg]` (3 miniature 1280x720 A/B/C), `numeri_it.py` (numeri, decimali, % e anni in lettere per il campo `tts`), `setup.sh` (dipendenze e dati, da lanciare per primo), `wiki.py cartella "Voce" ...` (coordinate e testo delle voci di Wikipedia italiana per verificare i fatti), `foto_multi.py lista.txt cartella` (foto di più luoghi in parallelo da righe "cartella|query"). Per un video lungo con classifica: copia `esempi/evasione-iva/genera_storyboard.py` (copione.md → storyboard.json, con scelta_foto.json ed etichette.json).

## La memoria
- `sistema/archivio.json`: storico_canale (tutti i video del canale), video_pubblicati (i video preparati dal sistema: Khadim li pubblica; statistiche.py li ritrova per titolo, con views 1g/3g/7g/30g, formato, leva del titolo, esperimento), idee_usate, esperimenti, cosa_funziona.pesi_formati.
- `sistema/dati.json` (Khadim: "un file con i dati delle ricerche video e dei nostri video"): dati grezzi che si accumulano e non si cancellano. `ricerche` (ogni ricerca di idee.py: canali, video analizzati, i 100 migliori outlier), `video_nicchia` (ogni outlier con le views nel tempo), `nostri_video` (ogni video del canale con views giorno per giorno, data di pubblicazione e like dal feed RSS). Lo scrivono idee.py e statistiche.py; `python3 sistema/dati.py riepilogo` per leggerlo, `python3 sistema/dati.py csv cartella` per Excel/Fogli. Usalo per scegliere le idee (un outlier che continua a crescere vale più di uno fermo) e per valutare gli esperimenti.
- `sistema/regole_apprese.md`: le regole imparate. Seguile; aggiornale con data e prova.
- Le correzioni di Khadim sono regole confermate: scrivile subito in regole_apprese.md.

## Come si usa in Claude Code
- Il giro completo del giorno è il comando `/video-del-giorno` (file `.claude/commands/video-del-giorno.md`). Con un argomento: `/video-del-giorno le 10 isole più belle d'Italia`.
- Per farlo partire ogni giorno da solo: in una sessione cloud di questo archivio usa `/schedule` e chiedi "ogni giorno alle 5:41 esegui /video-del-giorno".
