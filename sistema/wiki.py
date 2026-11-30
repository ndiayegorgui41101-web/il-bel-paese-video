#!/usr/bin/env python3
"""Coordinate e testo delle voci di Wikipedia italiana, per verificare i fatti del copione.
Dal cloud l'API di Wikipedia risponde spesso 429 e WebFetch può essere bloccato: qui si legge la pagina
(coordinate da wgCoordinates o dal box geo) e il wikitesto con ?action=raw.
Uso: python3 wiki.py cartella "Voce 1" "Voce 2" ...   -> cartella/<voce>.txt + cartella/coords.json (lon, lat)
     python3 wiki.py cartella --cerca "Voce" "parola"  -> frasi della voce che contengono la parola"""
import json, os, re, sys, time, urllib.parse, urllib.request

UA = {"User-Agent": "Mozilla/5.0 (IlBelPaeseVideo/1.0)"}


def leggi(url):
    for k in range(3):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read().decode("utf-8", "replace")
        except Exception:
            time.sleep(4 * (k + 1))
    return ""


def voce(titolo):
    u = "https://it.wikipedia.org/wiki/" + urllib.parse.quote(titolo.replace(" ", "_"))
    html, raw = leggi(u), leggi(u + "?action=raw")
    m = re.search(r'wgCoordinates":\{"lat":([\d.\-]+),"lon":([\d.\-]+)', html) or \
        re.search(r'"latitude":"([\d.\-]+)","longitude":"([\d.\-]+)"', html)
    coord = [float(m.group(2)), float(m.group(1))] if m else None
    if raw.lstrip().lower().startswith("{{disambigua"):
        coord = None  # pagina di disambiguazione: usare "Nome (Italia)"
    return coord, raw


def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    if sys.argv[2] == "--cerca":
        raw = open(os.path.join(out, sys.argv[3].replace("/", "_") + ".txt"), encoding="utf-8").read()
        for f in re.findall(r"[^.\n]{0,200}" + re.escape(sys.argv[4]) + r"[^.\n]{0,200}", raw)[:6]:
            print("-", f.strip())
        return
    cp = os.path.join(out, "coords.json")
    coords = json.load(open(cp)) if os.path.exists(cp) else {}
    for t in sys.argv[2:]:
        c, raw = voce(t)
        open(os.path.join(out, t.replace("/", "_") + ".txt"), "w", encoding="utf-8").write(raw)
        coords[t] = c
        print(t, c if c else "(coordinate non trovate: voce senza coordinate o disambigua)")
        time.sleep(1)
    json.dump(coords, open(cp, "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
