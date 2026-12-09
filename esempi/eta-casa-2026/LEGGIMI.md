# A che età si lascia casa in Europa (9/12/2026) — in attesa della voce
Lavoro in lavoro/2026-12-09/ (foto, anteprime e miniature non sono su GitHub).
1. `mkdir -p lavoro/2026-12-09 && cp -r esempi/eta-casa-2026/* lavoro/2026-12-09/`
2. Foto: `python3 sistema/foto_multi.py lavoro/2026-12-09/foto_lista.txt lavoro/2026-12-09/foto 4 6`; controllare con le griglie che i numeri in scelta_foto.json siano le stesse foto (skopje 02-04 e 06 sono il ponte Fatih Sultan Mehmet di Istanbul, copenaghen 01 non è Nyhavn, roma 01-03/05/06 sono interni).
3. Voce: `python3 sistema/voce.py lavoro/2026-12-09/storyboard.json lavoro/2026-12-09/audio`, poi `cd lavoro/2026-12-09 && python3 genera_storyboard.py` (rilegge le durate da audio/), poi geo_video.py e i capitoli nella descrizione dai tempi veri.
4. Miniature: miniatura_storyboard.json in mini_prev/ → --preview → `miniatura.py mini_prev/prev_00.37.png miniature --testo "CHI RESTA A CASA?" --sopra "" --t 0 --t 0 --foto foto/zagabria/03.jpg --fuoco 0.62,0.5 --zoom 1.15`
Fonti: Eurostat yth_demo_030 (agg. 16/4/2026, dati 2014-2025, in dati/), ilc_lvps08 (agg. 20/10/2026); Wikipedia it (Tommaso Padoa-Schioppa, Belgrado, Skopje). Distanze in linea d'aria calcolate dalle coordinate.
