#!/usr/bin/env python3
"""Ricerca idee per i video lunghi (gratis, yt-dlp): cerca nella nicchia (IT + estero),
calcola quante volte ogni video supera la mediana del suo canale (outlier score)
e assegna un formato. I pesi dei formati che funzionano sul NOSTRO canale (archivio) alzano il punteggio.
Uso: python3 idee.py --archivio archivio.json --out /tmp/idee.json
Ogni ricerca viene anche salvata in sistema/dati.json (vedi dati.py).
"""
import argparse, json, re, statistics, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import dati

QUERY = ["classifica regioni italiane", "province più ricche d'italia", "città italiane dove vivere",
         "paesi europei qualità della vita", "borghi italiani", "posti abbandonati italia", "isole italiane",
         "confini strani europa", "enclave italia", "storia d'italia mappa", "perché l'italia", "costo della vita italia",
         "città più visitate italia", "paesi dove vivono più italiani", "italia vs", "regioni più povere",
         "geografia italia curiosità", "mappe italia",
         "strange borders europe", "why italy is", "geography of italy", "european countries ranked",
         "richest regions europe", "abandoned towns italy", "map explains"]
NOSTRO = "UCz49zs1kz5Ix1DwytxUmBKA"  # il nostro canale non è un'idea
MEDIANA_MIN = 1000  # canali troppo piccoli: un video da 20.000 sembra x100 ma è rumore
CANALI = ["@geopop", "@NovaLectio", "@RealLifeLore", "@Geographics", "@TheGeographyNow", "@WendoverProductions",
          "@JohnnyHarris", "@PolyMatter", "@Atlasprologue"]
FORMATI = [("Classifica", r"classific|top \d|\d+ (città|regioni|province|paesi|posti|borghi|isole)|ranked|richest|poorest|più |meno "),
           ("Confine strano / enclave", r"confin|enclave|exclave|border|frontier"),
           ("Perché…?", r"perch|why|come mai"),
           ("Storia", r"storia|histor|impero|empire|secol|guerra|war"),
           ("Confronto / vs", r"\bvs\b|contro|differenz|difference|meglio"),
           ("Luoghi abbandonati / misteri", r"abbandon|abandon|fantasma|ghost|mister|mystery|segret"),
           ("Vivere / costo della vita", r"vivere|living|costo|cost|pension|stipend|salari|affitt|rent")]


def _run(args, timeout):
    try:
        out = subprocess.run(["yt-dlp", *args], capture_output=True, text=True, timeout=timeout).stdout
    except subprocess.TimeoutExpired:
        return []
    rows = []
    for l in out.splitlines():
        try:
            rows.append(json.loads(l))
        except json.JSONDecodeError:
            pass
    return rows


def ytdlp(args, timeout=200):
    """Views lette SENZA lingua (in italiano yt-dlp legge "1,2 Mln" come 12 e falsa le mediane),
    titoli presi dalla versione italiana (senza lingua YouTube li traduce in inglese)."""
    rows = _run(args, timeout)
    it = {r.get("id"): r.get("title") for r in _run(["--extractor-args", "youtube:lang=it", *args], timeout)}
    for r in rows:
        r["title"] = it.get(r.get("id")) or r.get("title")
    return rows


def formato(t):
    t = (t or "").lower()
    for nome, rx in FORMATI:
        if re.search(rx, t):
            return nome
    return "Altro"


def canale(url, n=30):
    vids = [v for v in ytdlp(["--flat-playlist", "-j", "--playlist-end", str(n), url]) if v.get("view_count")
            and (v.get("duration") or 0) >= 240]
    if len(vids) < 5 or NOSTRO in url:
        return []
    med = statistics.median(v["view_count"] for v in vids)
    nome = vids[0].get("playlist_channel") or vids[0].get("playlist_uploader") or url.split("/")[-2]
    return [{"canale": v.get("channel") or v.get("uploader") or nome, "titolo": v.get("title"), "views": v["view_count"],
             "mediana": int(med), "score": round(v["view_count"] / max(med, 1), 1), "durata": v.get("duration"),
             "link": f"https://www.youtube.com/watch?v={v.get('id')}"} for v in vids]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--archivio"); ap.add_argument("--out", default="/tmp/idee.json")
    a = ap.parse_args()
    A = json.load(open(a.archivio, encoding="utf-8")) if a.archivio else {}
    pesi = A.get("cosa_funziona", {}).get("pesi_formati", {})
    usati = {u.get("link") for u in A.get("idee_usate", [])}
    # 1) ricerca: trova i canali della nicchia
    urls = {f"https://www.youtube.com/{h}/videos" for h in CANALI}
    with ThreadPoolExecutor(6) as ex:
        for res in ex.map(lambda q: ytdlp(["--flat-playlist", "-j", f"ytsearch25:{q}"]), QUERY):
            for v in res:
                if (v.get("duration") or 0) >= 240 and v.get("channel_url"):
                    urls.add(v["channel_url"].rstrip("/") + "/videos")
    # 2) outlier per canale
    with ThreadPoolExecutor(8) as ex:
        rows = [r for res in ex.map(canale, sorted(urls)) for r in res]
    for r in rows:
        r["formato"] = formato(r["titolo"])
        r["punteggio"] = round(r["score"] * pesi.get(r["formato"], 0.3 if r["formato"] == "Altro" else 1.0), 2)  # fuori nicchia in basso
    rows = list({r["link"]: r for r in rows}.values())  # stesso canale trovato con due indirizzi -> un video solo
    hits = sorted((r for r in rows if r["score"] >= 2 and r["views"] >= 20000 and r["mediana"] >= MEDIANA_MIN and r["link"] not in usati),
                  key=lambda r: r["punteggio"], reverse=True)
    json.dump(hits[:150], open(a.out, "w"), ensure_ascii=False, indent=1)
    dati.registra_ricerca(len(urls), len(rows), hits)  # memoria permanente delle ricerche (sistema/dati.json)
    print(f"{len(urls)} canali, {len(rows)} video, {len(hits)} outlier -> {a.out}")


if __name__ == "__main__":
    sys.exit(main())
