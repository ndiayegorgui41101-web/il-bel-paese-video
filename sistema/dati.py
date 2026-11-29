#!/usr/bin/env python3
"""Archivio dei DATI (sistema/dati.json): ricerche video della nicchia e numeri dei nostri video, giorno per giorno.
Lo scrivono idee.py (ricerche) e statistiche.py (nostri video). Non si cancella niente: si aggiunge.

Struttura di dati.json:
- ricerche: una voce per ogni ricerca -> data, canali analizzati, video analizzati, outlier trovati (i migliori 100)
- video_nicchia: {id: titolo, canale, link, formato, durata, mediana_canale, prima_volta, rilevazioni [[data, views, score]]}
  -> ogni video outlier visto almeno una volta, con le sue views nel tempo (cresce ancora? era un fuoco di paglia?)
- nostri_video: {id: titolo, link, durata, pubblicato, del_sistema, rilevazioni [[data, views, like, commenti]]}
  -> tutti i video del nostro canale con la storia delle views (una rilevazione al giorno)

Uso:
  python3 sistema/dati.py riepilogo            # cosa c'è dentro, in breve
  python3 sistema/dati.py csv cartella_out     # esporta nostri_video.csv e ricerche.csv (si aprono con Excel/Fogli)
"""
import csv, json, os, re, sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, "dati.json")
MAX_OUTLIER_PER_RICERCA = 100


def vid_id(link):
    m = re.search(r"v=([\w-]{11})", link or "")
    return m.group(1) if m else (link or "")


def carica(path=PATH):
    if os.path.exists(path):
        D = json.load(open(path, encoding="utf-8"))
    else:
        D = {}
    D.setdefault("nota", "Dati grezzi: ricerche della nicchia e numeri dei nostri video nel tempo. "
                         "Lo aggiornano idee.py e statistiche.py; le decisioni stanno in archivio.json.")
    for k in ("ricerche",):
        D.setdefault(k, [])
    for k in ("video_nicchia", "nostri_video"):
        D.setdefault(k, {})
    return D


def salva(D, path=PATH):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(D, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)


def _aggiungi_rilevazione(lista, riga):
    """Una rilevazione al giorno: se oggi c'è già, la sostituisce."""
    if lista and lista[-1][0] == riga[0]:
        lista[-1] = riga
    else:
        lista.append(riga)


def registra_ricerca(canali, analizzati, outlier, oggi=None, path=PATH):
    oggi = (oggi or date.today()).isoformat()
    D = carica(path)
    top = outlier[:MAX_OUTLIER_PER_RICERCA]
    D["ricerche"].append({"data": oggi, "canali": canali, "video_analizzati": analizzati, "outlier_trovati": len(outlier),
                          "migliori": [{"id": vid_id(r["link"]), "punteggio": r.get("punteggio"), "score": r.get("score"),
                                        "views": r.get("views")} for r in top]})
    for r in top:
        v = D["video_nicchia"].setdefault(vid_id(r["link"]), {
            "titolo": r.get("titolo"), "canale": r.get("canale"), "link": r.get("link"), "formato": r.get("formato"),
            "durata": r.get("durata"), "prima_volta": oggi, "rilevazioni": []})
        v["mediana_canale"] = r.get("mediana")
        v.setdefault("rilevazioni", [])
        _aggiungi_rilevazione(v["rilevazioni"], [oggi, r.get("views"), r.get("score")])
    salva(D, path)
    return D


def registra_nostri(video, titoli_sistema=(), oggi=None, path=PATH):
    """video: lista di dict con titolo, link, views, durata e (se noti) pubblicato, like, commenti."""
    oggi = (oggi or date.today()).isoformat()
    sist = {re.sub(r"[^a-z0-9]+", " ", (t or "").lower()).strip() for t in titoli_sistema}
    D = carica(path)
    for x in video:
        if x.get("views") is None:
            continue
        v = D["nostri_video"].setdefault(vid_id(x["link"]), {"titolo": x.get("titolo"), "link": x.get("link"), "rilevazioni": []})
        v["titolo"] = x.get("titolo") or v.get("titolo")
        for k in ("durata", "pubblicato"):
            if x.get(k):
                v[k] = x[k]
        v["del_sistema"] = re.sub(r"[^a-z0-9]+", " ", (v["titolo"] or "").lower()).strip() in sist
        _aggiungi_rilevazione(v["rilevazioni"], [oggi, x.get("views"), x.get("like"), x.get("commenti")])
    salva(D, path)
    return D


def views_a_giorni(v, giorni):
    """Views del video dopo N giorni dalla pubblicazione (la prima rilevazione da quel giorno in poi)."""
    if not v.get("pubblicato"):
        return None
    p = date.fromisoformat(v["pubblicato"])
    for d, views, *_ in v["rilevazioni"]:
        if (date.fromisoformat(d) - p).days >= giorni:
            return views
    return None


def riepilogo(D):
    nv, nn, rc = D["nostri_video"], D["video_nicchia"], D["ricerche"]
    print(f"dati.json: {len(nv)} nostri video, {len(nn)} video della nicchia, {len(rc)} ricerche")
    if rc:
        r = rc[-1]
        print(f"ultima ricerca {r['data']}: {r['canali']} canali, {r['video_analizzati']} video, {r['outlier_trovati']} outlier")
        for m in r["migliori"][:5]:
            v = nn.get(m["id"], {})
            print(f"  x{m['score']}  {m['views']:>9,} views  {v.get('canale')}: {v.get('titolo')}")
    if nv:
        top = sorted(nv.values(), key=lambda v: -(v["rilevazioni"][-1][1] or 0))[:5]
        print("nostri video più visti:")
        for v in top:
            print(f"  {v['rilevazioni'][-1][1]:>9,} views  {v['titolo']}")


def esporta_csv(D, out):
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "nostri_video.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["titolo", "link", "pubblicato", "durata_min", "del_sistema", "views_oggi", "like", "commenti",
                    "views_7g", "views_30g", "ultima_rilevazione"])
        for v in sorted(D["nostri_video"].values(), key=lambda v: v.get("pubblicato") or "", reverse=True):
            d, views, like, com = (v["rilevazioni"][-1] + [None] * 4)[:4]
            w.writerow([v["titolo"], v["link"], v.get("pubblicato", ""), round((v.get("durata") or 0) / 60, 1),
                        "sì" if v.get("del_sistema") else "", views, like or "", com or "",
                        views_a_giorni(v, 7) or "", views_a_giorni(v, 30) or "", d])
    with open(os.path.join(out, "ricerche.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["data_ricerca", "posizione", "punteggio", "volte_la_media", "views", "mediana_canale", "canale",
                    "titolo", "formato", "durata_min", "link"])
        for r in D["ricerche"]:
            for i, m in enumerate(r["migliori"], 1):
                v = D["video_nicchia"].get(m["id"], {})
                w.writerow([r["data"], i, m["punteggio"], m["score"], m["views"], v.get("mediana_canale"), v.get("canale"),
                            v.get("titolo"), v.get("formato"), round((v.get("durata") or 0) / 60, 1), v.get("link")])
    print("CSV in", out)


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("riepilogo", "csv"):
        sys.exit(__doc__)
    D = carica()
    riepilogo(D) if sys.argv[1] == "riepilogo" else esporta_csv(D, sys.argv[2] if len(sys.argv) > 2 else "dati_csv")
