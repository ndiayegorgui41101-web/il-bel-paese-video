# Il Bel Paese — Shorts: ricetta base (motore attuale su GitHub)

> **Dal 18/12/2026 il MONTAGGIO degli Shorts si fa con sistema/ggt2 (vedi sistema/ggt2/STILE.md), scelto da Khadim.** Di questo file valgono ancora argomenti, voce, pubblicazione e orari; la "Ricetta minima" con geo_video.py è sostituita.

Nota: il sistema automatico degli Shorts (attività programmata "Shorts mappe") usa sistema/stile_shorts.md, che arriva con l'aggiornamento "qualità GeoGlobeTales" (look ggt, lente, personaggi 3D). Questo file vale solo per il comando /short con il motore attuale.

Formato e regole degli Shorts (9:16, 40–60 secondi) che il sistema fa e pubblica da solo 5 volte al giorno.
Valgono anche tutte le regole fisse di CLAUDE.md (zero fatti inventati, coordinate da Wikipedia, foto con licenza commerciale, Bibbia del brand).

## Ricetta minima (provata il 07/12/2026, Short "Livigno", esempi/short-livigno/)
- 7–9 scene, una frase per scena, 110–140 parole in tutto (con la voce Alex a speed 108 ≈ 55 s).
- Scena 1 = gancio in 4 secondi: una domanda o un fatto strano sull'Italia ("In Italia c'è un paese dove non si paga l'IVA... e non è un errore."), camera che piomba dall'Europa sul luogo, etichetta grande in alto (tag rosso).
- Poi: dove siamo (satellite, comune/regione in blu, Paese vicino in rosso), 1–2 curiosità con mappa animata (percorsi, icone), un momento storico su mappa antica (`vintage` con `year`), 2 scene di foto vere (`photos` con 2 foto ciascuna), chiusura "Tu lo sapevi? Seguici: l'Italia e il mondo, mappa per mappa."
- Etichette corte, in alto o al centro (y 380–1000), mai nel quarto basso dello schermo (lì ci sono i pulsanti dell'app).
- Le emoji NON vanno nel testo delle etichette (escono quadratini): usare `icons` con `emoji`.
- Partenza della camera: zoom 5,0–5,6 sull'Italia (sotto 5 si vede l'Africa e il Sahara riempie lo schermo).
- `"format": "9:16"`, `"crf": 23`, `"maxrate": "3500k"` (file da 20–30 MB: vengono ospitati su GitHub).
- Niente sottotitoli, niente personaggio o avatar (canale faceless).

## Voce
Vsub `text_to_speech`, voce "Alex - Clear, Friendly": voiceId GXzylzeKEOD0MXHodIiM, voiceStyle {speed 108, stability 45, similarityBoost 80, style 20}. Una chiamata per scena (testo `tts`, numeri in lettere), scaricare in audio/sNNN.mp3. Mai gli strumenti video di Vsub.

## Argomenti che funzionano per gli Shorts
Curiosità geografiche con l'Italia dentro: enclavi ed exclavi (Campione d'Italia), confini strani, paesi con regole speciali (Livigno senza IVA), record (il paese più alto, il comune più piccolo), fiumi e laghi divisi, isole, microstati (San Marino, Vaticano), "perché qui si parla tedesco/francese/sloveno", città gemelle sul confine (Gorizia–Nova Gorica). Ogni Short = un solo luogo o un solo fatto.
Prima di scegliere: controllare sistema/shorts_archivio.json (mai ripetere un argomento).

## Pubblicazione (Khadim: pubblico, commenti TikTok sì, conferma musica TikTok accettata il 07/12/2026)
1. mp4 su ndiayegorgui41101-web/il-bel-paese-media, cartella shorts/AAAA-MM-GG_HHMM_argomento.mp4 (commit normale e push su main). Le release GitHub sono bloccate dalle sessioni di Claude; il force push non va usato. Link pubblico: https://raw.githubusercontent.com/ndiayegorgui41101-web/il-bel-paese-media/main/shorts/<file>
2. YouTube Short con Metricool: brand "Il Bel Paese" (blogId 8335002), timezone Europe/Rome, youtubeData {type "short", privacy "public", madeForKids false, titolo ≤ 70 caratteri, tag}. Descrizione: 1–2 frasi, fonti, crediti (file _crediti.txt), hashtag con #shorts.
3. Facebook (pagina Il Bel Paese, id 1495287003661916) e TikTok (il_bel_paese, id _000NtaXMt5USURok2XLhUnbr1LE71j4BQEc) con vidIQ: vidiq_video_upload dall'URL pubblico, vidiq_social_post_draft_create con lo stesso publishAt, TikTok {privacyLevel PUBLIC_TO_EVERYONE, allowComment true, musicUsageConfirmed true}, poi vidiq_social_post_publish.
4. Controllo con vidiq_social_post_status e Metricool getScheduledPosts; annotare link e stato in sistema/shorts_archivio.json.

## Orari (Khadim 07/12/2026: 5 Shorts al giorno)
08:00, 11:00, 14:00, 17:00, 20:00 (ora italiana).
