# Gli stipendi più alti d'Europa (6/12/2026) — in attesa della voce
Lavoro in lavoro/2026-12-06/ (foto, anteprime e miniature non sono su GitHub).
1. `mkdir -p lavoro/2026-12-06 && cp esempi/stipendi-europa-2026/* lavoro/2026-12-06/`
2. Foto: `python3 sistema/foto_multi.py lavoro/2026-12-06/foto_lista.txt lavoro/2026-12-06/foto 3 6`, poi controllare con le griglie che i numeri in scelta_foto.json siano le stesse foto (helsinki 04-06 e roma 02/03/05/06 erano sbagliate); in foto/madrid/crediti.json togliere "Español&#58; " dall'autore.
3. Voce: `python3 sistema/voce.py lavoro/2026-12-06/storyboard.json lavoro/2026-12-06/audio`, poi `cd lavoro/2026-12-06 && python3 genera_storyboard.py` (rilegge le durate da audio/), poi geo_video.py e i capitoli nella descrizione dai tempi veri.
4. Miniature: miniatura_storyboard.json in mini_prev/ → --preview → `miniatura.py mini_prev/prev_00.37.png miniature --testo "CHI GUADAGNA DI PIÙ?" --sopra "" --t 0 --t 0 --foto foto/copenaghen/05.jpg --fuoco 0.55,0.62 --zoom 1.3`
Fonti: Eurostat nama_10_fte (agg. 6/11/2026), earn_mw_cur (luglio 2026), prc_ppp_ind (2024), demo_pjan (2025); Fondazione Migrantes RIM 2026; Wikipedia it (Disastro di Marcinelle, Finlandia).
