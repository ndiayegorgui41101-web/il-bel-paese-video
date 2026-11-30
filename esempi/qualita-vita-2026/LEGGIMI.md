# Qualità della vita 2026 — video del 30/11/2026 (in attesa della voce)
Per riprendere il lavoro in una nuova sessione (la cartella lavoro/ non è su GitHub):
1. `mkdir -p lavoro/2026-11-30 && cp esempi/qualita-vita-2026/* lavoro/2026-11-30/`
2. Foto: `python3 sistema/foto_multi.py lavoro/2026-11-30/foto_lista.txt lavoro/2026-11-30/foto 4 6`
   (controllare con le griglie che i numeri NN in scelta_foto.json e genera_storyboard.py siano ancora le stesse foto: Commons può cambiare l'ordine dei risultati)
3. `cd lavoro/2026-11-30 && python3 genera_storyboard.py` → storyboard.json
4. Voce: `python3 sistema/voce.py lavoro/2026-11-30/storyboard.json lavoro/2026-11-30/audio`, poi rigenerare lo storyboard (i tempi delle etichette si adattano all'audio) e montare con geo_video.py.
5. Miniature: miniature_storyboard.json (--preview) → miniatura.py (A mappa divisa 60/47 "LA TUA PROVINCIA?", B top 10 blu / ultime 10 rosse "DOVE SI VIVE MEGLIO?", C foto Firenze 02).
Testi pronti (titoli, descrizione, tag, commento): nel messaggio a Khadim del 30/11.
