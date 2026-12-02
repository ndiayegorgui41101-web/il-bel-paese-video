# Le regioni d'Europa dove si vive più a lungo (Eurostat 2024) — video del 02/12/2026 (in attesa della voce)
Per riprendere il lavoro in una nuova sessione (la cartella lavoro/ non è su GitHub):
1. `bash sistema/setup.sh` (scarica anche data/nuts2.geojson, le regioni europee NUTS 2)
2. `mkdir -p lavoro/2026-12-02 && cp esempi/longevita-2026/* lavoro/2026-12-02/`
3. Foto: `python3 sistema/foto_multi.py lavoro/2026-12-02/foto_lista.txt lavoro/2026-12-02/foto 4 6`
   (controllare con le griglie che i numeri NN in scelta_foto.json siano ancora le stesse foto: ATTENZIONE, "Trento Piazza Duomo" 01 è Lecce)
4. `cd lavoro/2026-12-02 && python3 genera_storyboard.py --elenco` → storyboard.json
5. Voce: `python3 sistema/voce.py lavoro/2026-12-02/storyboard.json lavoro/2026-12-02/audio`, poi rigenerare lo storyboard (i tempi si adattano all'audio), montare con geo_video.py e ricalcolare i minuti dei capitoli in testi_da_copiare.txt.
6. Miniature: storyboard di una scena satellite (Italia blu, le 9 regioni estere rosse, camera 5.5, 45.5, 5.4), --preview, poi miniatura.py con --testo "CHI VIVE DI PIÙ?" --fuoco 0.42,0.55 --zoom 1.25 --foto foto/altoadige/01.jpg
Dati: le_*.json e pop.json scaricati dall'API Eurostat il 2/12/2026 (si legge dal cloud con curl).
