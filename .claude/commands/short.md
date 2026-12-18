---
description: Fa uno Short di mappe per Il Bel Paese e lo pubblica (YouTube con Metricool, Facebook e TikTok con vidIQ) all'orario indicato
---
Prepari e pubblichi UNO Short di mappe (9:16, 40–60 s) per "Il Bel Paese". Orario di pubblicazione (ora italiana): $ARGUMENTS (se vuoto: il prossimo tra 08:00, 11:00, 14:00, 17:00, 20:00 che sia almeno 20 minuti nel futuro). Parla in italiano, breve. Usa Python ogni volta che è possibile.
Segui CLAUDE.md, sistema/ggt2/STILE.md (LO STILE DEGLI SHORTS dal 18/12/2026: motore ggt2, scelto da Khadim), sistema/shorts_ricetta_base.md (argomenti, pubblicazione, orari) e sistema/regole_apprese.md. Modello: sistema/ggt2/esempio/marsili.json.

1. SETUP: bash sistema/setup.sh e bash sistema/ggt2/setup.sh. Leggi sistema/shorts_archivio.json (argomenti già fatti: mai ripeterli).
2. ARGOMENTO: una curiosità geografica con l'Italia dentro (vedi elenco in shorts_ricetta_base.md), verificabile su Wikipedia (python3 sistema/wiki.py lavoro/short-<data>-<ora>/wiki "Voce" ...) più una seconda fonte. Dato incerto = fuori.
3. COPIONE: 7–9 frasi (110–140 parole), gancio nei primi 4 secondi, chiusura "Tu lo sapevi? Seguici: l'Italia e il mondo, mappa per mappa." Parole vietate del brand mai.
4. VOCE: Vsub text_to_speech, una chiamata per scena, voce Alex (voiceId GXzylzeKEOD0MXHodIiM, speed 108, stability 45, similarityBoost 80, style 20); scarica in audio/s001.mp3, s002.mp3...
5. VOCE UNICA E TEMPI: unisci audio/s001.mp3, s002.mp3... in voce.wav (ffmpeg concat), poi python3 sistema/ggt2/parole.py voce.wav lavoro/.../ggt2 (parole con i secondi). Se serve una scenetta a cartoni, genera l'illustrazione 9:16 con Canva come spiega STILE.md.
6. MONTAGGIO (motore ggt2, NON geo_video.py): storyboard.json come sistema/ggt2/esempio/marsili.json (globo → mappa satellite con camera continua → 3D o cartoon quando l'argomento lo permette → mappa antica per la storia), ogni elemento sulla parola che lo nomina. Anteprima: node sistema/ggt2/render_map.mjs storyboard.json lavoro/.../ggt2 --still t1,t2,... e guarda i fotogrammi; correggi. Video: bash sistema/ggt2/build.sh storyboard.json voce.wav <file>.mp4 lavoro/.../ggt2 (effetti sonori veri e sottotitoli automatici). Controlla 1080x1920, -14 LUFS e 6 fotogrammi del video finale.
7. PUBBLICAZIONE (Khadim ha già approvato la pubblicazione automatica: pubblico, commenti TikTok sì, conferma musica TikTok accettata): segui la sezione "Pubblicazione" di shorts_ricetta_base.md con l'orario scelto. Se un passaggio fallisce, riprova una volta; se fallisce ancora, pubblica sugli altri e annota l'errore.
8. ARCHIVIO: aggiungi in sistema/shorts_archivio.json {data, ora, argomento, titolo, fonti, file, link YouTube/Facebook/TikTok, stato}; commit (Co-Authored-By: Claude) di shorts_archivio.json e push su main. Mai commit di video o lavoro/ in questo repository.
9. Invia a Khadim con SendUserMessage due righe: argomento, titolo, orario e link (o l'errore).
