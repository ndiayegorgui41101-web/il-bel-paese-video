# Le 10 regioni d'Europa con più turisti (8/12/2026) — in attesa della voce
Lavoro in lavoro/2026-12-08/ (foto, anteprime e miniature non sono su GitHub).
1. `mkdir -p lavoro/2026-12-08 && cp esempi/turismo-regioni-2026/* lavoro/2026-12-08/`
2. Foto: `python3 sistema/foto_multi.py lavoro/2026-12-08/foto_lista.txt lavoro/2026-12-08/foto 3 6` e poi `foto_lista2.txt`; controllare con le griglie che i numeri in scelta_foto.json siano le stesse foto.
3. Coordinate e fatti: `cd lavoro/2026-12-08 && python3 ../../sistema/wiki.py wiki "Isole Canarie" "Teide" ...` (elenco in copione_scene.py).
4. Voce: `python3 sistema/voce.py lavoro/2026-12-08/storyboard.json lavoro/2026-12-08/audio`, poi `cd lavoro/2026-12-08 && python3 genera_storyboard.py` (rilegge le durate da audio/), poi geo_video.py e i capitoli nella descrizione dai tempi veri.
5. Miniature: miniatura_storyboard.json in mini_prev/ → --preview → `miniatura.py mini_prev/prev_00.37.png miniature --testo "CHI HA PIÙ TURISTI?" --sopra "" --t 0 --t 0 --foto foto/venezia/03.jpg --fuoco 0.56,0.5 --zoom 1.15`
Fonti: Eurostat tour_occ_nin2 (2024) e demo_r_d2jan; Istat, I flussi turistici - Anno 2024; Wikipedia it.
