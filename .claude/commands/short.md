---
description: Fa uno Short di mappe per Il Bel Paese e lo pubblica (YouTube con Metricool, Facebook e TikTok con vidIQ) all'orario indicato
---
Prepari e pubblichi UNO Short di mappe (9:16, 40–60 s) per "Il Bel Paese". Orario di pubblicazione (ora italiana): $ARGUMENTS (se vuoto: il prossimo tra 08:00, 11:00, 14:00, 17:00, 20:00 che sia almeno 20 minuti nel futuro). Parla in italiano, breve. Usa Python ogni volta che è possibile.
Segui CLAUDE.md, sistema/shorts_ricetta_base.md (la ricetta) e sistema/regole_apprese.md. Modello: esempi/short-livigno/storyboard.json.

1. SETUP: bash sistema/setup.sh. Leggi sistema/shorts_archivio.json (argomenti già fatti: mai ripeterli).
2. ARGOMENTO: una curiosità geografica con l'Italia dentro (vedi elenco in shorts_ricetta_base.md), verificabile su Wikipedia (python3 sistema/wiki.py lavoro/short-<data>-<ora>/wiki "Voce" ...) più una seconda fonte. Dato incerto = fuori.
3. COPIONE: 7–9 frasi (110–140 parole), gancio nei primi 4 secondi, chiusura "Tu lo sapevi? Seguici: l'Italia e il mondo, mappa per mappa." Parole vietate del brand mai.
4. VOCE: Vsub text_to_speech, una chiamata per scena, voce Alex (voiceId GXzylzeKEOD0MXHodIiM, speed 108, stability 45, similarityBoost 80, style 20); scarica in audio/s001.mp3, s002.mp3...
5. FOTO: python3 sistema/foto_commons.py "<luogo>" lavoro/.../foto_<luogo> 8; guarda griglia.jpg con Read e scarta le foto di altri luoghi.
6. MONTAGGIO: storyboard.json (format 9:16, crf 23, maxrate 3500k), anteprima con --preview, guarda il foglio dei fotogrammi, correggi; poi il render con --audio. Controlla 3 fotogrammi del video finale.
7. PUBBLICAZIONE (Khadim ha già approvato la pubblicazione automatica: pubblico, commenti TikTok sì, conferma musica TikTok accettata): segui la sezione "Pubblicazione" di shorts_ricetta_base.md con l'orario scelto. Se un passaggio fallisce, riprova una volta; se fallisce ancora, pubblica sugli altri e annota l'errore.
8. ARCHIVIO: aggiungi in sistema/shorts_archivio.json {data, ora, argomento, titolo, fonti, file, link YouTube/Facebook/TikTok, stato}; commit (Co-Authored-By: Claude) di shorts_archivio.json e push su main. Mai commit di video o lavoro/ in questo repository.
9. Invia a Khadim con SendUserMessage due righe: argomento, titolo, orario e link (o l'errore).
