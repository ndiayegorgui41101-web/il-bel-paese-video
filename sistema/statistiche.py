#!/usr/bin/env python3
"""Aggiorna archivio.json con i numeri dei video lunghi del canale (gratis, yt-dlp).
Uso: python3 statistiche.py archivio.json
- storico_canale: tutti i video lunghi del canale (titolo, link, views) -> per non ripetere argomenti
- video_pubblicati: per i nostri video del sistema riempie views 1g/3g/7g/30g quando hanno quei giorni
- pesi_formati: mediana views 7g del formato / mediana di tutti (tra 0.5 e 2.0), se il formato ha >= 2 video
"""
import json, statistics, subprocess, sys, re
from datetime import date, datetime

CANALE = "https://www.youtube.com/channel/UCz49zs1kz5Ix1DwytxUmBKA/videos"


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def main(path):
    A = json.load(open(path, encoding="utf-8"))
    out = subprocess.run(["yt-dlp", "--extractor-args", "youtube:lang=it", "--flat-playlist", "-j", "--playlist-end", "200", CANALE],
                         capture_output=True, text=True, timeout=600).stdout
    vids = []
    for line in out.splitlines():
        try:
            d = json.loads(line)
        except json.JSONDecodeError:
            continue
        vids.append({"titolo": d.get("title"), "link": f"https://www.youtube.com/watch?v={d.get('id')}",
                     "views": d.get("view_count"), "durata": d.get("duration")})
    if vids:
        A["storico_canale"] = vids
    oggi = date.today()
    by_title = {norm(v["titolo"]): v for v in vids}
    for v in A.get("video_pubblicati", []):
        m = by_title.get(norm(v.get("titolo")))
        if not m:
            continue
        v.setdefault("link", m["link"])
        try:
            giorni = (oggi - datetime.strptime(v["data"], "%Y-%m-%d").date()).days
        except Exception:
            continue
        vv = v.setdefault("views", {})
        for k, g in (("1g", 1), ("3g", 3), ("7g", 7), ("30g", 30)):
            if giorni >= g and k not in vv and m["views"] is not None:
                vv[k] = m["views"]
    # pesi dei formati sul NOSTRO canale
    pub = [v for v in A.get("video_pubblicati", []) if v.get("views", {}).get("7g") is not None]
    if pub:
        med_all = statistics.median(v["views"]["7g"] for v in pub) or 1
        pesi = {}
        for f in {v.get("formato") for v in pub}:
            vs = [v["views"]["7g"] for v in pub if v.get("formato") == f]
            if len(vs) >= 2:
                pesi[f] = round(min(2.0, max(0.5, statistics.median(vs) / med_all)), 2)
        A.setdefault("cosa_funziona", {})["pesi_formati"] = pesi
    json.dump(A, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(vids)} video nel canale; {len(pub)} nostri video con views a 7 giorni")


if __name__ == "__main__":
    main(sys.argv[1])
