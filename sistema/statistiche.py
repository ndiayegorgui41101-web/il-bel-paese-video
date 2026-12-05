#!/usr/bin/env python3
"""Aggiorna archivio.json con i numeri dei video lunghi del canale (gratis, yt-dlp).
Uso: python3 statistiche.py archivio.json
- storico_canale: tutti i video lunghi del canale (titolo, link, views) -> per non ripetere argomenti
- video_pubblicati: per i nostri video del sistema riempie views 1g/3g/7g/30g quando hanno quei giorni
- dati.json (dati.py): views di ogni nostro video giorno per giorno, data di pubblicazione e like (feed RSS, ultimi video)
- pesi_formati: mediana views 7g del formato / mediana di tutti (tra 0.5 e 2.0), se il formato ha >= 2 video
"""
import json, statistics, subprocess, sys, re
from datetime import date, datetime
import dati

CANALE = "https://www.youtube.com/channel/UCz49zs1kz5Ix1DwytxUmBKA/videos"
FEED = "https://www.youtube.com/feeds/videos.xml?channel_id=UCz49zs1kz5Ix1DwytxUmBKA"


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def abbina(prep, vids):
    """Trova sul canale il video preparato dal sistema anche se Khadim ha cambiato un po' il titolo
    (es. "I 10 Paesi che Evadono più Tasse" -> "I 10 Paesi Che Evadono Più Tasse in Europa.").
    Ordine: link già noto, titolo identico, titolo contenuto nell'altro, parole in comune + durata simile."""
    if prep.get("link"):
        for v in vids:
            if v["link"] == prep["link"]:
                return v
    t = norm(prep.get("titolo"))
    for v in vids:
        if norm(v["titolo"]) == t:
            return v
    best, punti = None, 0
    pw = set(t.split())
    for v in vids:
        vt = norm(v["titolo"])
        vw = set(vt.split())
        jac = len(pw & vw) / max(1, len(pw | vw))
        dur_ok = prep.get("durata") and v.get("durata") and abs(int(prep["durata"]) - int(v["durata"])) <= 5
        p = jac + (0.5 if dur_ok else 0) + (0.4 if (t and (t in vt or vt in t)) else 0)
        if p > punti:
            best, punti = v, p
    return best if punti >= 0.9 else None


def feed_rss():
    """Feed RSS pubblico del canale (ultimi 15 video, Shorts compresi): data di pubblicazione e like.
    yt-dlp sul singolo video da server cloud viene bloccato dal controllo anti-bot di YouTube; il feed no."""
    import urllib.request, xml.etree.ElementTree as ET
    ns = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015", "m": "http://search.yahoo.com/mrss/"}
    try:
        xml = urllib.request.urlopen(urllib.request.Request(FEED, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read()
    except Exception as e:
        print("feed RSS non disponibile:", e)
        return {}
    out = {}
    for e in ET.fromstring(xml).findall("a:entry", ns):
        vid = e.findtext("yt:videoId", namespaces=ns)
        stelle = e.find("m:group/m:community/m:starRating", ns)
        out[vid] = {"pubblicato": (e.findtext("a:published", namespaces=ns) or "")[:10] or None,
                    "like": int(stelle.get("count")) if stelle is not None and stelle.get("count") else None}
    return out


def main(path):
    A = json.load(open(path, encoding="utf-8"))
    def flat(extra):
        return subprocess.run(["yt-dlp", *extra, "--flat-playlist", "-j", "--playlist-end", "200", CANALE],
                              capture_output=True, text=True, timeout=600).stdout
    # views SENZA lingua (in italiano "1,2 Mln" diventa 12), titoli in italiano (senza lingua YouTube li traduce)
    out = flat([])
    titoli_it = {}
    for line in flat(["--extractor-args", "youtube:lang=it"]).splitlines():
        try:
            d = json.loads(line); titoli_it[d.get("id")] = d.get("title")
        except json.JSONDecodeError:
            pass
    vids = []
    for line in out.splitlines():
        try:
            d = json.loads(line)
        except json.JSONDecodeError:
            continue
        vids.append({"titolo": titoli_it.get(d.get("id")) or d.get("title"), "link": f"https://www.youtube.com/watch?v={d.get('id')}",
                     "views": d.get("view_count"), "durata": d.get("duration")})
    if vids:
        A["storico_canale"] = vids
        # dati.json: storia giorno per giorno; data di pubblicazione e like dal feed RSS (video recenti)
        rss = feed_rss()
        for v in vids:
            v.update(rss.get(dati.vid_id(v["link"]), {}))
        dati.registra_nostri(vids, [x.get("titolo") for x in A.get("video_pubblicati", [])]
                             + [x.get("titolo_pubblicato") for x in A.get("video_pubblicati", []) if x.get("titolo_pubblicato")]
                             + [m["titolo"] for x in A.get("video_pubblicati", []) for m in [abbina(x, vids)] if m])
        for v in vids:  # archivio.json resta leggero
            for k in ("pubblicato", "like", "commenti"):
                v.pop(k, None)
    oggi = date.today()
    D = dati.carica()
    for v in A.get("video_pubblicati", []):
        m = abbina(v, vids)
        if not m:
            continue
        v.setdefault("link", m["link"])
        if norm(m["titolo"]) != norm(v.get("titolo")):
            v["titolo_pubblicato"] = m["titolo"]  # titolo scelto da Khadim
        dv = D.get("nostri_video", {}).get(dati.vid_id(m["link"]), {})
        if dv.get("pubblicato"):
            v["pubblicato"] = dv["pubblicato"]
        try:  # i giorni si contano dalla PUBBLICAZIONE, non dal giorno in cui il video è stato preparato
            giorni = (oggi - datetime.strptime(v.get("pubblicato") or v["data"], "%Y-%m-%d").date()).days
        except Exception:
            continue
        vv = v.setdefault("views", {})
        for k, g in (("1g", 1), ("3g", 3), ("7g", 7), ("30g", 30)):
            if giorni >= g and k not in vv and m["views"] is not None:
                vv[k] = m["views"]
    # pesi dei formati sul NOSTRO canale
    pub = [v for v in A.get("video_pubblicati", []) if (v.get("views") or {}).get("7g") is not None]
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
