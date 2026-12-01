# Regioni con più italiani all'estero (RIM 2026) — video del 01/12/2026 (in attesa della voce)
Per riprendere il lavoro in una nuova sessione (la cartella lavoro/ non è su GitHub):
1. `mkdir -p lavoro/2026-12-01 && cp esempi/italiani-estero-2026/* lavoro/2026-12-01/`
2. Foto: `python3 sistema/foto_multi.py lavoro/2026-12-01/foto_lista.txt lavoro/2026-12-01/foto 6 6` più `reggiocal|Reggio Calabria`, `cosenza|Cosenza centro storico`, `campobasso|Campobasso`
   (controllare con le griglie che i numeri NN in scelta_foto.json siano ancora le stesse foto)
3. `cd lavoro/2026-12-01 && python3 genera_storyboard.py --elenco` → storyboard.json (etichette.json usa i numeri di scena: ricontrollarli con --elenco)
4. Voce: `python3 sistema/voce.py lavoro/2026-12-01/storyboard.json lavoro/2026-12-01/audio`, poi rigenerare lo storyboard (i tempi si adattano all'audio) e montare con geo_video.py.
5. Miniature: A = Italia con le 10 regioni blu e Molise/Basilicata/Calabria rosse "DA DOVE PARTONO?"; B = mondo con Italia blu e Argentina/Germania/Brasile rossi; C = foto Termoli o Palermo.
Fonte: Sintesi RIM 2026, https://www.migrantes.it/wp-content/uploads/sites/50/2026/11/RIM2026_Sintesi.pdf
