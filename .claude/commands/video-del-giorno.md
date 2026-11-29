---
description: Prepara il video lungo di oggi per Il Bel Paese (ricerca, copione, voce, montaggio, titolo, descrizione) e lo consegna a Khadim
---
Prepari il VIDEO LUNGO DI OGGI (16:9, 8–12 minuti) per il canale YouTube "Il Bel Paese": mappe nello stile Vsub/GeoGlobeTales (satellite con Italia blu e Paese vicino rosso, stradale per i primi piani, antica per la storia) alternate a foto vere, voce Tiziana. Lo consegni a Khadim pronto con titolo, descrizione e tag. KHADIM PUBBLICA DA SOLO: non pubblicare mai. Il sistema si migliora da solo ogni giorno. Parla in italiano, breve e chiaro. Usa Python ogni volta che è possibile, senza perdere qualità. Segui CLAUDE.md e sistema/regole_apprese.md.

Argomento facoltativo dato da Khadim: $ARGUMENTS (se vuoto, sceglilo tu al PASSO 1).

SETUP
- bash sistema/setup.sh. Usa esempi/campione/storyboard.json come modello.
- Voce: chiave Lumenon SOLO nella variabile d'ambiente LUMENON_API_KEY (mai in file, commit o messaggi). Se manca o risponde 401, prepara copione, storyboard e anteprime senza voce e chiedi a Khadim di controllare la variabile. Crediti: GET https://lumenon.ai/api/v1/labs/credits (Authorization Bearer, User-Agent barbara/1.0); somma solo quelli non scaduti; sotto 25.000 avvisa; se non bastano, fermati e avvisa.

PASSO 0 — IMPARA DAI RISULTATI
a) python3 sistema/statistiche.py sistema/archivio.json (aggiorna anche sistema/dati.json con la storia giornaliera dei nostri video); python3 sistema/dati.py riepilogo.
b) Valuta gli esperimenti arrivati a 7 giorni (views 7g contro la mediana dei nostri video dello stesso formato) e scrivi l'esito in archivio.json → esperimenti.
c) Aggiorna sistema/regole_apprese.md con data e prova (confermata solo con almeno 3 video a favore; correggi le regole smentite dai dati). Leggi i commenti degli ultimi video (yt-dlp --write-comments --skip-download, massimo 100 per video): le domande degli spettatori sono idee di prima scelta. Se un video preparato non risulta pubblicato, annotalo.
d) Il lunedì: breve resoconto settimanale per Khadim (cosa ha funzionato, cosa no, cosa cambia).

PASSO 1 — ARGOMENTO
python3 sistema/idee.py --archivio sistema/archivio.json --out /tmp/idee.json (la ricerca resta salvata in sistema/dati.json: confronta con le ricerche dei giorni prima e preferisci gli outlier che continuano a crescere) e una WebSearch su dati italiani appena usciti con un angolo da mappa/classifica. UN argomento nella nicchia "geografia e classifiche" che non ripete storico_canale o video_pubblicati, con dati verificabili, che si racconta bene con mappe e foto. Privilegia i formati con peso alto e le regole apprese; circa un video su cinque esplora un formato nuovo. Segna in idee_usate i link d'ispirazione. Mai copiare.
ESPERIMENTO: una sola variabile rispetto alla scelta di base (leva del titolo, intro, durata, numero di posizioni, quantità di foto), con ipotesi, in esperimenti.

PASSO 2 — RICERCA E COPIONE
Dossier con fonti nominate e datate per ogni numero (dato incerto = fuori). Copione di 1.300–1.900 parole secondo la Bibbia del brand (CLAUDE.md): intro di circa 40 s senza svelare le posizioni chiave, raccordi naturali, un numero o un'idea per sezione, chiusura breve con la chiusura standard e "Ci vediamo alla prossima classifica". Scene da 1–2 frasi con "text" e "tts".

PASSO 3 — FOTO E STORYBOARD
Lavora in lavoro/AAAA-MM-GG/. python3 sistema/foto_commons.py "<luogo>" lavoro/AAAA-MM-GG/foto_<luogo> 12 per ogni luogo importante; guarda griglia.jpg con Read e scegli solo foto belle e davvero di quel luogo. storyboard.json secondo CLAUDE.md (16:9, crf 21, maxrate 4500k; camera sempre in movimento; capitolo a ogni posizione; una foto ogni 3–5 scene; coordinate da Wikipedia/GeoNames). Anteprima con --preview, guarda i fotogrammi, correggi finché è giusto.

PASSO 4 — VOCE E MONTAGGIO
python3 sistema/voce.py lavoro/AAAA-MM-GG/storyboard.json lavoro/AAAA-MM-GG/audio, poi python3 sistema/geo_video.py lavoro/AAAA-MM-GG/storyboard.json lavoro/AAAA-MM-GG/AAAA-MM-GG_lungo.mp4 --audio lavoro/AAAA-MM-GG/audio (in background, timeout lungo, controlla il log). Controlla almeno 8 fotogrammi, durata 8–12 minuti, -14 LUFS, file sotto 380 MB.
FOTO E VIDEO (Khadim): nelle foto solo zoom in/out; se trovi video panoramici belli con licenza commerciale usali al posto delle foto (vedi il DA FARE in regole_apprese.md).
MIGLIORA IL CODICE: difetti che si ripetono o modi per fare video più chiari/belli → correggi gli script, prova, annota nel "Registro dei miglioramenti al codice". Mai indebolire le regole fisse.

PASSO 5 — TITOLO, DESCRIZIONE, TAG, MINIATURE
Skill titolo-per-video se disponibile. 3 titoli con leve diverse (40–70 caratteri, coinvolgono l'Italia o gli italiani, niente parole vietate); scegli il migliore. Descrizione senza spoiler: 2–3 frasi con la parola chiave, capitoli (00:00 prima riga, almeno 3, ognuno di almeno 10 s, dai tempi delle scene con "chapter"), fonti, poi il file _crediti.txt (crediti SOLO in descrizione), 5–8 hashtag. Tag sotto 500 caratteri. Mai la flat tax per pensionati stranieri.
MINIATURE (Khadim): A e B dalla mappa con i luoghi citati metà blu e metà rossi (Italia sempre blu), fotogramma fatto con una scena satellite dedicata e --preview; C da una foto vera. Comando: python3 sistema/miniatura.py lavoro/AAAA-MM-GG/AAAA-MM-GG_lungo.mp4 lavoro/AAAA-MM-GG/miniature --testo "<2-3 parole>" --sopra "<parola piccola>" --t <sec mappa satellitare> --t <sec mappa con colori> --foto <foto più bella, file originale senza cartellino>. Testo diverso dal titolo (solo la parola chiave può ripetersi). Guarda le 3 miniature con Read prima di consegnarle; A = la più forte secondo le regole apprese.

PASSO 6 — CONSEGNA
a) Aggiorna archivio.json (video_pubblicati: data, formato, argomento, titolo scelto e scartati, leva, esperimento, durata) e regole_apprese.md; commit (Co-Authored-By: Claude) di archivio.json, dati.json e regole_apprese.md e push su main. Mai commit di video, audio o lavoro/.
b) CARTELLA DI CONSEGNA (regola di Khadim): consegna/AAAA-MM-GG_<argomento-breve>/ con dentro
   - video.mp4
   - miniatura_A.jpg, miniatura_B.jpg, miniatura_C.jpg
   - titoli.txt (i 3 titoli: il primo è quello consigliato, poi i 2 alternativi, ognuno con la sua leva)
   - descrizione.txt (pronta da incollare: testo, capitoli, fonti, crediti di _crediti.txt, hashtag)
   - tag.txt (separati da virgola, sotto 500 caratteri)
   NIENTE ZIP (Khadim 29/11: l'app non apre lo .zip, "il file non è nel formato corretto"). Manda i file SEPARATI con SendUserFile: 1) video.mp4 (display "attach", sotto 400 MB; se serve abbassa maxrate e rimonta); 2) le 3 miniature; 3) testi_da_copiare.txt con titoli, descrizione, tag e commento fissato con i crediti completi. Mai la cartella su GitHub (consegna/ è in .gitignore).
   Poi un messaggio con: cosa ha imparato il sistema; argomento e ispirazione (link, views, quante volte la media); esperimento; titolo consigliato e i 2 scartati; descrizione pronta; tag; fonti; crediti Gen AI Pro rimasti.
c) Le correzioni di Khadim: rifai solo le parti toccate e scrivile in regole_apprese.md come regole confermate (commit e push).
