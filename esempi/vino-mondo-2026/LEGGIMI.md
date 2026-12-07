# I 10 Paesi che producono più vino al mondo (7/12/2026) — in attesa della voce
Lavoro in lavoro/2026-12-07/ (foto, anteprime e miniature non sono su GitHub).
1. `mkdir -p lavoro/2026-12-07 && cp esempi/vino-mondo-2026/* lavoro/2026-12-07/`
2. Foto: `python3 sistema/foto_multi.py lavoro/2026-12-07/foto_lista.txt lavoro/2026-12-07/foto 3 6` e poi `foto_lista2.txt` (Langhe e Prosecco con query diverse); controllare con le griglie che i numeri in scelta_foto.json siano le stesse foto (lamancha 01/05/06 sono Lanzarote: non usarle).
3. Voce: `python3 sistema/voce.py lavoro/2026-12-07/storyboard.json lavoro/2026-12-07/audio`, poi `cd lavoro/2026-12-07 && python3 genera_storyboard.py` (rilegge le durate da audio/), poi geo_video.py e i capitoli nella descrizione dai tempi veri.
4. Miniature: miniatura_storyboard.json in mini_prev/ → --preview → `miniatura.py mini_prev/prev_00.37.png miniature --testo "CHI FA PIÙ VINO?" --sopra "" --t 0 --t 0 --foto foto/langhe2/01.jpg --fuoco 0.56,0.5 --zoom 1.25`
Fonti: OIV World Wine Production Outlook, prime stime 2026 (18/11/2026); Fondazione Migrantes RIM 2026; Wikipedia it (Langhe-Roero e Monferrato, Colline del Prosecco, Stellenbosch, Mendoza).
