# I 10 Paesi che comprano più prodotti italiani (4/12/2026) — in attesa della voce
Lavoro in lavoro/2026-12-04/ (foto, anteprime e miniature non sono su GitHub).
1. `mkdir -p lavoro/2026-12-04 && cp esempi/export-paesi-2026/* lavoro/2026-12-04/`
2. Foto: `python3 sistema/foto_multi.py lavoro/2026-12-04/foto_lista.txt lavoro/2026-12-04/foto 3 6` (poi controllare con le griglie che i numeri in scelta_foto.json siano le stesse foto: genova 04-06 e milano 03 erano sbagliate)
3. Voce: `python3 sistema/voce.py lavoro/2026-12-04/storyboard.json lavoro/2026-12-04/audio`, poi `cd lavoro/2026-12-04 && python3 genera_storyboard.py` (rilegge le durate da audio/), poi geo_video.py e i capitoli nella descrizione dai tempi veri.
4. Miniature: miniatura_storyboard.json (Europa, Italia blu, metà rossi) → --preview → `miniatura.py miniatura_mappa.png miniature --testo "CHI COMPRA ITALIANO?" --sopra "" --t 0 --t 0 --foto foto/genova/01.jpg --fuoco 0.55,0.5 --zoom 1.3`
Fonti: Rapporto ICE 2025-2026, Appendice statistica (https://www.ice.it/it/sites/default/files/inline-files/RCE_-_Sintesi_e_Appendice_Statistica.pdf), Tavole 3, 16, 21; nota stampa Istat-ICE (https://www.istat.it/wp-content/uploads/2026/07/NOTA-STAMPA_ISTAT-ICE_2026.pdf); Migrantes RIM 2026 Sintesi; Eurostat demo_pjan 2025.
