# Le 10 regioni italiane con più siti Unesco (5/12/2026) — in attesa della voce
Lavoro in lavoro/2026-12-05/ (foto, anteprime e miniature non sono su GitHub).
1. `mkdir -p lavoro/2026-12-05 && cp esempi/unesco-regioni-2026/* lavoro/2026-12-05/`
2. Foto: `python3 sistema/foto_multi.py lavoro/2026-12-05/foto_lista.txt lavoro/2026-12-05/foto 4 6` (poi controllare con le griglie che i numeri in scelta_foto.json siano le stesse foto; "teatri" deve essere il Teatro dell'Aquila di Fermo, NON il Teatro della Fortuna di Fano, che non fa parte del sito Unesco; "torino" e "mantova" davano 0 foto: in scelta_foto torino = venaria/05; "prosecco" dava solo cantine: la scena è una mappa).
3. Voce: `python3 sistema/voce.py lavoro/2026-12-05/storyboard.json lavoro/2026-12-05/audio`, poi `cd lavoro/2026-12-05 && python3 genera_storyboard.py` (rilegge le durate da audio/), poi geo_video.py e i capitoli nella descrizione dai tempi veri.
4. Miniature: miniatura_storyboard.json (regioni metà blu metà rosse) → --preview → `miniatura.py miniatura_mappa.png miniature --testo "QUALE REGIONE VINCE?" --sopra "" --t 0 --t 0 --foto foto/venezia/01.jpg --fuoco 0.52,0.5 --zoom 1.25`
Fonti: Wikipedia it "Patrimoni dell'umanità d'Italia" (lista Unesco, tabella per regione, 2026); AGI 26/07/2026; Farnesina luglio 2026; greenMe 02/08/2026.
Conteggio: siti propri + condivisi; a parità passa avanti chi ha più siti propri (Piemonte 3 > Puglia 2 > Friuli 1; Sicilia 7 propri > Emilia-Romagna e Campania 5, pari merito al 5° posto).
