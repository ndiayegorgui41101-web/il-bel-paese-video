# Il Bel Paese — regole apprese (video lunghi automatici)

Questo file è il "cervello" che migliora da solo. Il giro giornaliero lo legge PRIMA di fare qualsiasi cosa e lo aggiorna quando i dati lo giustificano.
Ogni regola ha: data, prova (quali video e numeri), stato (ipotesi / confermata). Una regola diventa "confermata" solo con almeno 3 video a favore, oppure se la dice Khadim.
Non si toccano mai le regole fisse di CLAUDE.md (fatti verificati, niente numeri inventati, voce e brand).

## Regole di partenza (29/11/2026, da Khadim e dallo storico del canale)
- [confermata - Khadim] Stile mappe come il video Vsub di Campione: satellite per il presente (Italia blu, Paese vicino rosso), stradale per i primi piani, mappa antica crema con l'anno in grande per la storia; in mezzo momenti con foto vere (flash bianco, zoom lento, cartellino col nome).
- [confermata - Khadim] Video lungo 16:9, uno al giorno, voce Tiziana (v4, 0.95).
- [confermata - Khadim] Pubblico 55+ che guarda sulla TV: ritmo calmo, voce enciclopedica, un sorriso garbato ogni tanto, mai sarcasmo; intro breve (circa 40 s) che incuriosisce senza svelare la classifica; chiusura breve dopo l'ultima rivelazione.
- [confermata - Khadim] Niente numeri indice (tipo "238 con media 100"): posizioni relative a parole. Numeri e anni scritti in lettere nel testo per la voce.
- [confermata - Khadim] Gli iscritti amano l'Italia: anche sui temi esteri il titolo coinvolge l'Italia o gli italiani.
- [confermata - Khadim 29/11] Consegna: MAI lo zip (l'app non lo apre). File separati: video.mp4, le 3 miniature, testi_da_copiare.txt (titoli, descrizione, tag, commento fissato).
- [confermata - Khadim 29/11, superata dalla riga sopra per lo zip] Consegna in una cartella per video: video.mp4, 3 miniature (A/B/C), titoli.txt (3 titoli, il primo consigliato), descrizione.txt, tag.txt. Khadim pubblica da solo.
- [confermata - Khadim 29/11] Intro di 30–45 secondi, poi si parte subito con la classifica. Niente sezioni di spiegazione del metodo ("come si misura"): se serve una precisazione sulla fonte, una frase sola dentro l'intro.
- [confermata - Khadim 29/11] Le classifiche "di soldi" si fanno in cifra (euro), non in percentuale; la percentuale può comparire come dettaglio o nel finale.
- [confermata - Khadim 29/11] Foto vere in TUTTE le sezioni (anche nelle posizioni veloci: almeno una foto per posizione).
- [confermata - Khadim 29/11] Video lungo: almeno 10 minuti. Per stimare la durata: Tiziana legge circa 143 parole al minuto (misurato sul video delle tasse, 29/11), quindi servono almeno 1.450 parole di voce; ogni parola in più deve avere una fonte.
- [confermata - Khadim 29/11] Intro "fast pace": tagli ogni 1–3 secondi, foto vere di qualità in montaggi rapidi (scena foto con "photos": [...]), animazioni sulla mappa (camera che piomba dallo spazio, monete/icone che compaiono, numeri grandi che esplodono al centro). Quando si parla dell'Europa, sulla mappa è colorata in blu SOLO l'Italia.
- [confermata - Khadim 29/11] Nelle foto usare zoom in o zoom out (motion "in"/"out"), non lo scorrimento laterale (left/right).
- [confermata - Khadim 29/11] Se si trovano video panoramici belli (B-roll di città e paesaggi, licenza commerciale), meglio ancora delle foto. DA FARE: aggiungere a geo_video.py uno stile di scena "video" (clip mp4/webm tagliata sulla durata della frase, cartellino col nome, crediti in descrizione) e cercare clip su Wikimedia Commons (video CC) o Pixabay/Coverr (servono le chiavi API, da chiedere a Khadim).
- [confermata - Khadim 29/11] Miniatura: la mappa con i Paesi (o le regioni) citati nel video, metà in blu e metà in rosso (50-50); l'Italia sempre in blu. Come si fa: uno storyboard di una scena satellite con i fills (alpha 0.75), --preview per il fotogramma, poi miniatura.py sull'immagine con --fuoco per spostare la mappa a destra (esempio: lavoro del 29/11, video IVA).
- [confermata - Khadim 29/11] Testo della miniatura: una sola frase-domanda grande (es. "CHI EVADE PIÙ TASSE?", fino a 4 parole), senza la scritta piccola sopra/sotto (--sopra vuoto).
- [ipotesi - storico 29/11] Nello storico del canale i video più visti sono classifiche di ricchezza (province, comuni) e "fatti sull'Italia": da verificare con i nostri dati.

## Esperimenti in corso
(un esperimento per video: una sola variabile cambiata rispetto alla scelta di base; esito a 7 giorni rispetto alla mediana dei nostri video dello stesso formato)

- [esperimento - Khadim 29/11] Ritmo "loading bar": le prime posizioni velocissime (circa 20 s), poi ogni posizione dura di più fino al podio (secondo e primo posto quasi 2 minuti ciascuno). Ipotesi: lo spettatore sente che il video corre e resta fino in fondo. Misura: retention e views a 7 giorni contro la mediana delle nostre classifiche. Primo video: "IVA mancante in Europa" (copione 29/11).

## Registro dei miglioramenti al codice
- 29/11/2026: prima versione (geo_video.py: satellite/stradale/antica/foto, capitoli, effetti sonori sintetizzati, musica leggera; voce.py per scena; foto_commons.py; idee.py; statistiche.py).
- 29/11/2026: setup.sh scarica i font Poppins e Crimson Text (prima il motore si fermava); nuovo miniatura.py (3 miniature 1280x720 da fotogrammi del video e da una foto originale); consegna in cartella zip.
- 29/11/2026: nuovo sistema/dati.json + dati.py (ricerche e numeri dei nostri video nel tempo, mai cancellati; export CSV). Corretto un errore di lettura: con lingua italiana yt-dlp leggeva "1,2 Mln" come 12 (mediane dei canali grandi sbagliate, punteggi fino a x60.000): ora views senza lingua e titoli in italiano. idee.py: niente doppioni, niente nostro canale, canali con mediana sotto 1.000 esclusi, video fuori nicchia (formato Altro) con peso 0,3. statistiche.py: data di pubblicazione e like dal feed RSS (yt-dlp sul singolo video è bloccato dal controllo anti-bot di YouTube dai server cloud).
- 29/11/2026 (video prova tasse): voce.py salva gli ID delle richieste in tasks.json e non lascia mp3 vuoti (prima un download fallito faceva ripagare la voce); l'audio arriva da files.lumenon.ai. foto_commons.py: miniature a 1920 px, indirizzi thumb.wikimedia.org convertiti in upload.wikimedia.org, attesa più lunga sui 429. miniatura.py: --fuoco/--zoom per mettere il soggetto a destra (a sinistra il testo). Miniature: mai fotogrammi con numeri o etichette del video (spoiler e testo sovrapposto).
- 29/11/2026: evitare le foto di autori che aggiungono condizioni proprie oltre alla licenza (es. Wolfgang Moroder: "escluso l'uso sui social"): scegliere un'altra foto.
- 29/11/2026: dati Irpef per regione: open data MEF su base comunale (www1.finanze.gov.it), sommati per regione; i totali coincidono con la Sintesi MEF (197,4 mld, 42,8 mln contribuenti).
- 29/11/2026 (video IVA in Europa): esempi/evasione-iva/genera_storyboard.py trasforma il copione in storyboard (scene da 1-2 frasi, numeri in lettere con sistema/numeri_it.py, mappe e foto alternate, foto in ogni sezione). Etichette numeriche: l'anno si attacca solo se si riferisce a quel numero (prima nella stessa frase o "del 2023" subito dopo); le aliquote si scrivono "ALIQUOTA 23%"; l'IVA dovuta "IVA DOVUTA ..."; un aumento "+25 MILIARDI DAL 2019"; le stime "(STIMA)". Controllare sempre l'elenco etichette-frasi prima del montaggio e correggere a mano in etichette.json.
- 29/11/2026: l'API di Wikimedia Commons risponde 429 dagli indirizzi cloud condivisi: foto_commons.py ora cerca dalla pagina HTML e legge licenza/autore dalla scheda del file (più lento: 3 processi in parallelo, 4 foto per luogo). Unsplash da qui non va finché l'email dell'account non è confermata.
- 29/11/2026: Tiziana a 0,95 legge circa 143 parole al minuto; 1.505 parole = 11,5 minuti di voce, circa 11.600 crediti Lumenon.
- 29/11/2026: geo_video.py, montaggio foto: una scena "photo" può avere "photos": [{photo, tag, focus, motion, credit}, ...]; le foto si alternano a intervalli uguali con flash e whoosh a ogni taglio, le etichette restano sui tempi della scena. Usato nell'intro del video IVA.
