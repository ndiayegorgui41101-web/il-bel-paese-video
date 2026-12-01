#!/usr/bin/env python3
"""Copione (copione.md) -> storyboard.json per geo_video.py — Le 10 regioni con più italiani all'estero (RIM 2026).
Una scena = 1-2 frasi. Ogni posizione: scena mappa con capitolo, poi foto e mappe alternate (foto in ogni sezione).
Le regioni già svelate restano in blu chiaro: la cartina si riempie posizione dopo posizione.
Coordinate dei capoluoghi: Wikipedia italiana (sistema/wiki.py, 1/12/2026). Centri delle regioni: dal poligono ISTAT.
Uso: python3 genera_storyboard.py [--elenco]  (dalla cartella del lavoro)"""
import json, os, re, sys
QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, "..", "..", "sistema"))
from numeri_it import tts
import geopandas as gpd

COP = open(os.path.join(QUI, "copione.md"), encoding="utf-8").read()
REG = gpd.read_file(os.path.join(QUI, "..", "..", "data", "regioni.geojson"))
GEO = {"Trentino-Alto Adige": "Trentino-Alto Adige/Südtirol", "Valle d'Aosta": "Valle d'Aosta/Vallée d'Aoste"}

# Rapporto Italiani nel Mondo 2026, iscritti AIRE per regione di origine al 1/1/2026
AIRE = {"Toscana": 254111, "Emilia-Romagna": 292399, "Puglia": 397329, "Piemonte": 401301, "Calabria": 475159,
        "Lazio": 529405, "Campania": 600358, "Veneto": 659980, "Lombardia": 726252, "Sicilia": 855105}
NOMI = {k.upper(): k for k in AIRE}
# capoluoghi: coordinate da Wikipedia (it.wikipedia.org, 1/12/2026, lavoro/2026-12-01/wiki/coords.json)
CITTA = {"Firenze": (11.254167, 43.771389), "Bologna": (11.342778, 44.493889), "Bari": (16.866667, 41.125278),
         "Torino": (7.676111, 45.079167), "Reggio Calabria": (15.65, 38.114439), "Roma": (12.482778, 41.893056),
         "Napoli": (14.248611, 40.835833), "Venezia": (12.331944, 45.439722), "Milano": (9.19, 45.466944),
         "Palermo": (13.361262, 38.115658), "Campobasso": (14.6684, 41.561), "Matera": (16.6, 40.666667)}
CAPO = {"Toscana": "Firenze", "Emilia-Romagna": "Bologna", "Puglia": "Bari", "Piemonte": "Torino", "Calabria": "Reggio Calabria",
        "Lazio": "Roma", "Campania": "Napoli", "Veneto": "Venezia", "Lombardia": "Milano", "Sicilia": "Palermo"}
ZOOM = {"Toscana": 7.3, "Emilia-Romagna": 7.3, "Puglia": 7.0, "Piemonte": 7.2, "Calabria": 7.4, "Lazio": 7.5,
        "Campania": 7.6, "Veneto": 7.4, "Lombardia": 7.3, "Sicilia": 7.2}
ITALIA = (12.6, 42.0, 5.75)
EUROPA = (11.0, 45.0, 4.7)


def centro(n):
    g = REG[REG.reg_name == GEO.get(n, n)].geometry.union_all()
    p = g.representative_point()
    return [round(p.x, 3), round(p.y, 3)]


def foto(d, n, tag=None, motion="in", fx=0.5, fy=0.5):
    cr = [c for c in json.load(open(os.path.join(QUI, "foto", d, "crediti.json"))) if c["file"].endswith(f"/{n}.jpg")][0]
    x = {"photo": f"foto/{d}/{n}.jpg", "focus": [fx, fy], "motion": motion,
         "credit": f"Foto: {cr['author']} / Wikimedia Commons, {cr['license']} ({cr['url']})"}
    if tag:
        x["tag"] = tag
    return x


# frasi che aprono sempre una scena nuova (cambio di mappa o di idea)
STACCA = ["E oggi il Brasile", "Numeri alla mano", "Bologna, però", "Ma attenzione", "Eppure", "E dove si va", "Ma la provincia di Napoli",
          "E spostandoci verso il Gargano", "La provincia di Cosenza", "Insieme a Veneto", "Ma da dove", "Oggi vediamo", "E in vent'anni",
          "Sono più dei", "Tra il 1876", "Andavano", "Poi, dagli anni", "Milano, Roma, Torino", "Allargando", "E dove vivono", "Ma questa è",
          "E al primo posto c'è il Molise", "E tu,", "Ci vediamo", "Secondo le stime", "Le navi", "Si parte ancora", "Tra il 2015 e il 2025, più"]


def sezioni():
    corpo = COP.split("## INTRO", 1)[1].split("## Controllo dei fatti")[0]
    parti = re.split(r"^## ", "INTRO" + corpo, flags=re.M)
    out = []
    for p in parti:
        righe = p.strip().split("\n")
        titolo = righe[0].strip()
        testo = "\n".join(r for r in righe[1:] if not r.startswith("[VISIVO") and r.strip() != "---")
        frasi = [f for f in re.split(r"(?<=[.?!])\s+(?=[A-ZÈÉ])", " ".join(testo.split())) if f]
        scene, cur = [], []
        for f in frasi:
            if cur and any(f.startswith(k) for k in STACCA):
                scene.append(" ".join(cur)); cur = []
            cur.append(f)
            if len(" ".join(cur).split()) >= 14 or len(cur) == 2:
                scene.append(" ".join(cur)); cur = []
        if cur:
            if scene and len(" ".join(cur).split()) < 6:
                scene[-1] += " " + " ".join(cur)
            else:
                scene.append(" ".join(cur))
        m = re.match(r"POSIZIONE (\d+) — (.+)", titolo)
        out.append({"titolo": titolo, "pos": int(m.group(1)) if m else None, "reg": NOMI[m.group(2)] if m else None, "scene": scene})
    return out


AUDIO = {"dur": None}


def dur(testo):
    """durata della frase: dall'audio se c'è, altrimenti stima (Tiziana legge circa 143 parole al minuto)"""
    return AUDIO["dur"] or len(testo.split()) / 143 * 60


def dur_audio(n):
    f = os.path.join(QUI, "audio", f"s{n:03d}.mp3")
    if not os.path.exists(f):
        return None
    import subprocess
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                capture_output=True, text=True).stdout)


def quando(testo, parola):
    i = testo.find(parola)
    return round(max(0.2, dur(tts(testo)) * i / max(len(testo), 1)), 2) if i >= 0 else 0.6


def num(n):
    return f"{n:,}".replace(",", ".")


# foto per sezione (scelte guardando le griglie): [cartella, NN, cartellino, parola che la richiama]
FOTO = {}
ETI = {}  # scena (numero 1-based) -> etichetta scritta a mano (etichette.json); "!" = rossa


def main():
    FOTO.update({k: [tuple(x) for x in v] for k, v in json.load(open(os.path.join(QUI, "scelta_foto.json"), encoding="utf-8")).items()})
    if os.path.exists(os.path.join(QUI, "etichette.json")):
        ETI.update(json.load(open(os.path.join(QUI, "etichette.json"), encoding="utf-8")))
    geoms = {"italy": {"country": "Italy"}, "spain": {"country": "Spain"}, "germany": {"country": "Germany"},
             "switzerland": {"country": "Switzerland"}, "argentina": {"country": "Argentina"}, "brazil": {"country": "Brazil"},
             "usa": {"country": "United States of America"},
             "top10": {"region": [GEO.get(r, r) for r in AIRE]},
             "nordest": {"region": ["Veneto", "Friuli-Venezia Giulia", "Trentino-Alto Adige/Südtirol", "Emilia-Romagna"]},
             "sud4": {"region": ["Calabria", "Campania", "Puglia", "Sicilia"]},
             "ottocento3": {"region": ["Veneto", "Friuli-Venezia Giulia", "Piemonte"]},
             "trentino": {"region": ["Trentino-Alto Adige/Südtirol"]},
             "mezzogiorno": {"region": ["Abruzzo", "Molise", "Campania", "Puglia", "Basilicata", "Calabria", "Sicilia", "Sardegna"]},
             "molise": {"region": ["Molise"]}, "basilicata": {"region": ["Basilicata"]},
             "p_cosenza": {"province": ["Cosenza"]}, "p_foggia": {"province": ["Foggia"]}, "p_napoli": {"province": ["Napoli"]},
             "p_milano": {"province": ["Milano"]}, "p_bologna": {"province": ["Bologna"]}, "p_roma": {"province": ["Roma"]},
             "p_sei": {"province": ["Milano", "Roma", "Torino", "Napoli", "Treviso", "Bergamo"]},
             "mondo": {"file": "countries.geojson"}}
    for r in AIRE:
        geoms["r_" + r.split("-")[0].lower()] = {"region": [GEO.get(r, r)]}
    S = []
    cam = ITALIA
    svelate = []
    for sez in sezioni():
        reg, tit = sez["reg"], sez["titolo"]
        fl = FOTO.get(reg or tit, [])
        usate = set()
        if reg:
            gcur = "r_" + reg.split("-")[0].lower()
        for j, frase in enumerate(sez["scene"]):
            sc = {"text": frase, "tts": tts(frase)}
            n = len(S) + 1
            AUDIO["dur"] = dur_audio(n)
            prima = [{"geom": "r_" + r.split("-")[0].lower(), "color": "blue", "at": 0, "alpha": 0.22} for r in svelate if r != reg]
            # ------------------------------------------------------------ INTRO (fast pace)
            if tit == "INTRO":
                if "6 milioni" in frase:  # dallo spazio all'Italia, contatore
                    sc.update({"style": "satellite", "camera": [[0, 12.0, 44.0, 3.0], [0.05, *ITALIA, 1.4]],
                               "fills": [{"geom": "italy", "color": "blue", "at": 0.8, "alpha": 0.5}],
                               "labels": [{"at": quando(frase, "600"), "text": "6.630.284", "tag": True, "bg": "blue", "xy": [1460, 230], "size": 96},
                                          {"at": quando(frase, "all'estero"), "text": "ITALIANI ALL'ESTERO", "tag": True, "bg": "blue", "xy": [1460, 360], "size": 50}],
                               "sfx": [[0.05, "riser", -8]]})
                elif "stranieri" in frase:
                    sc.update({"style": "photo", "photos": [foto(*FOTO["INTRO"][0][:3]), foto(*FOTO["INTRO"][1][:3], "out"),
                                                            foto(*FOTO["INTRO"][2][:3])],
                               "labels": [{"at": quando(frase, "5 milioni"), "text": "STRANIERI IN ITALIA: 5.560.000", "tag": True, "bg": "red", "xy": [1300, 230], "size": 56}]})
                elif "2006" in frase:
                    sc.update({"style": "vintage", "vintage_land": ["europe"], "year": {"at": 0.1, "text": "2006", "y": 170, "size": 130},
                               "camera": [[0, 12.4, 42.4, 5.4, 0.5], [0.6, *ITALIA, 2.5]],
                               "labels": [{"at": quando(frase, "3 milioni"), "text": "3.106.000", "xy": [960, 330], "size": 80, "serif": True, "shadow": False, "color": [40, 30, 20]}]})
                elif "da dove" in frase or "Rapporto" in frase:
                    sc.update({"style": "photo", "photos": [foto(*FOTO["INTRO"][3][:3]), foto(*FOTO["INTRO"][4][:3], "out"),
                                                            foto(*FOTO["INTRO"][5][:3]), foto(*FOTO["INTRO"][6][:3], "out")],
                               "labels": [{"at": quando(frase, "Rapporto"), "text": "RAPPORTO ITALIANI NEL MONDO 2026", "tag": True, "bg": "blue", "xy": [960, 200], "size": 58}]})
                else:  # le dieci regioni si accendono, senza nomi; punto interrogativo
                    sc.update({"style": "satellite", "camera": [[0, *ITALIA], [0.05, 12.4, 41.8, 5.9, 1.6]],
                               "fills": [{"geom": "top10", "color": "blue", "at": quando(frase, "dieci"), "alpha": 0.55}],
                               "labels": [{"at": quando(frase, "dieci"), "text": "TOP 10", "tag": True, "bg": "blue", "xy": [1500, 230], "size": 96}],
                               "icons": [{"at": quando(frase, "ribalta"), "emoji": "❓", "xy": [1500, 420], "size": 120}],
                               "sfx": [[quando(frase, "dieci"), "boom", -8], [quando(frase, "ribalta"), "ding", -6]]})
                    cam = (12.4, 41.8, 5.9)
                S.append(sc); continue
            # ------------------------------------------------------------ foto (una scena su due)
            usa_foto = bool(fl) and j % 2 == 1
            forza = [x for x in fl if len(x) > 3 and x[3] and x[3] in frase]
            if forza:
                usa_foto = True
            if any(k in frase for k in ("Le navi andavano", "per cittadini italiani residenti", "la prima meta", "Andavano soprattutto",
                                        "dove vivono, oggi", "Dopo l'Argentina", "Meno di 590", "Tra il 1876 e il 1900", "dal 1876 al 1976", "Nei primi anni",
                                        "Insieme a Veneto", "Appena 3.972", "Foggia", "Cosenza", "Napoli è anche", "Milano attira",
                                        "Bologna, però", "Roma attira", "Mezzogiorno al Centro-Nord", "queste sei province", "In media", "In Calabria", "In Basilicata", "Molise",
                                        "Ci vediamo", "il 44,5%")):
                usa_foto = False
            if usa_foto:
                libere = [x for x in fl if (x[0], x[1]) not in usate] or fl
                scelta = (forza[0] if forza else None) or libere[0]
                usate.add((scelta[0], scelta[1]))
                sc.update({"style": "photo", **foto(*scelta[:3], ["in", "out"][len(S) % 2])})
                if str(n) in ETI:
                    sc["labels"] = [{"at": 0.8, "text": ETI[str(n)].lstrip("!"), "tag": True, "bg": "red" if ETI[str(n)].startswith("!") else "blue", "xy": [1480, 260], "size": 66}]
                    sc["sfx"] = [[0.8, "ding", -8]]
                S.append(sc); continue
            # ------------------------------------------------------------ mappe
            sc["style"] = "satellite"
            fills, labels, extra = list(prima), [], {}
            if reg:
                lon, lat = centro(reg)
                z = ZOOM[reg]
                tgt = (lon + (0.15 if j % 4 == 2 else -0.1 if j else 0), lat + (0.06 if j % 2 == 0 and j else 0), z + 0.2 * (j % 3))
                fills.append({"geom": gcur, "color": "blue", "at": 0.5 if j == 0 else 0, "alpha": 0.55})
                if j == 0:
                    sc["chapter"] = f"Posizione {sez['pos']}"; sc["chapter_sub"] = reg
                    sc["camera"] = [[0, *cam], [0.1, *tgt, 1.8]]
                    labels.append({"at": 3.0, "text": reg.upper(), "lonlat": [lon, lat], "size": 64})
                    labels.append({"at": quando(frase, num(AIRE[reg])) + 0.2, "text": num(AIRE[reg]), "tag": True, "bg": "blue", "xy": [1480, 230], "size": 84})
                    c = CITTA[CAPO[reg]]
                    extra["icons"] = [{"at": 2.4, "emoji": "📍", "lonlat": list(c), "size": 76}]
                    extra["rings"] = [{"at": 2.6, "lonlat": list(c), "r": 40, "pulse": True}]
                    extra["sfx"] = [[quando(frase, num(AIRE[reg])) + 0.2, "coin", -8]]
                else:
                    sc["camera"] = [[0, *cam], [0.1, *tgt, 1.4]]
                cam = tgt
                # ---- scene speciali
                def vai(t, d=1.6):
                    nonlocal_cam[0] = t
                    sc["camera"] = [[0, *cam], [0.1, *t, d]]
                nonlocal_cam = [None]
                if "Insieme a Veneto" in frase:
                    vai((11.8, 45.6, 6.6))
                    fills = [{"geom": "nordest", "color": "blue", "at": 0.4, "alpha": 0.5}]
                    labels = [{"at": quando(frase, "quasi un italiano"), "text": "NORD-EST: 19,9%", "tag": True, "bg": "blue", "xy": [1480, 230], "size": 72}]
                if "Trento e Bolzano" in frase:
                    vai((11.3, 46.4, 7.4))
                    fills = [{"geom": "trentino", "color": "blue", "at": 0.3, "alpha": 0.55}]
                if "Bologna, però" in frase:
                    vai((11.35, 44.45, 8.6))
                    fills = [{"geom": "p_bologna", "color": "blue", "at": 0.3, "alpha": 0.55}]
                    labels = [{"at": quando(frase, "30 mila"), "text": "+30.000 GIOVANI LAUREATI", "tag": True, "bg": "blue", "xy": [1400, 230], "size": 60}]
                if "Appena 3.972" in frase:
                    vai((12.4, 43.2, 6.3))
                    fills = list(prima) + [{"geom": "r_piemonte", "color": "blue", "at": 0, "alpha": 0.55}, {"geom": "r_puglia", "color": "red", "at": quando(frase, "Puglia"), "alpha": 0.55}]
                    labels = [{"at": 0.3, "text": "401.301", "lonlat": centro("Piemonte"), "tag": True, "bg": "blue", "size": 48},
                              {"at": quando(frase, "Puglia"), "text": "397.329", "lonlat": centro("Puglia"), "tag": True, "bg": "red", "size": 48},
                              {"at": quando(frase, "3.972"), "text": "+3.972", "tag": True, "bg": "blue", "xy": [1500, 230], "size": 84}]
                if "Foggia" in frase:
                    vai((15.6, 41.5, 8.3))
                    fills = [{"geom": "p_foggia", "color": "red", "at": 0.3, "alpha": 0.55}]
                    labels = [{"at": quando(frase, "12 mila"), "text": "-12.000 GIOVANI LAUREATI", "tag": True, "bg": "red", "xy": [1400, 230], "size": 60}]
                if "Cosenza" in frase:
                    vai((16.3, 39.5, 8.2))
                    fills = [{"geom": "p_cosenza", "color": "red", "at": 0.3, "alpha": 0.55}]
                    labels = [{"at": quando(frase, "11 mila"), "text": "-11.000 GIOVANI LAUREATI", "tag": True, "bg": "red", "xy": [1400, 230], "size": 60}]
                if "Napoli è anche" in frase or "Ma la provincia di Napoli" in frase or "Nessun'altra provincia" in frase:
                    vai((14.3, 40.85, 9.0))
                    fills = [{"geom": "p_napoli", "color": "red", "at": 0.3, "alpha": 0.55}]
                    labels = [{"at": quando(frase, "34 mila"), "text": "-34.000 GIOVANI LAUREATI", "tag": True, "bg": "red", "xy": [1400, 230], "size": 60}]
                if "Milano attira" in frase:
                    vai((9.15, 45.45, 9.0))
                    fills = [{"geom": "p_milano", "color": "blue", "at": 0.3, "alpha": 0.55}]
                    labels = [{"at": quando(frase, "81 mila"), "text": "+81.000 GIOVANI LAUREATI", "tag": True, "bg": "blue", "xy": [1400, 230], "size": 60}]
                if "Roma attira" in frase:
                    vai((12.6, 41.9, 8.4))
                    fills = [{"geom": "p_roma", "color": "blue", "at": 0.3, "alpha": 0.55}]
                    labels = [{"at": quando(frase, "27 mila"), "text": "+27.000 GIOVANI LAUREATI", "tag": True, "bg": "blue", "xy": [1400, 230], "size": 60}]
                if "queste sei province" in frase:
                    vai((11.2, 43.3, 5.9))
                    fills = [{"geom": "p_sei", "color": "blue", "at": 0.3, "alpha": 0.6}]
                    labels = [{"at": quando(frase, "un quarto"), "text": "QUASI 1 PARTENZA SU 4", "tag": True, "bg": "blue", "xy": [1460, 230], "size": 64}]
                if "più di un milione di persone" in frase or "Meno di 590" in frase:
                    vai((13.0, 42.0, 5.9))
                    fills = [{"geom": "mezzogiorno", "color": "red", "at": 0.3, "alpha": 0.5}]
                    extra["routes"] = [{"id": "nord", "at": 0.8, "dur": 2.5, "pts": [[15.8, 39.6], [14.6, 41.0], [12.6, 42.6], [11.0, 44.5], [9.4, 45.4]]}]
                    extra["icons"] = [{"at": 0.8, "emoji": "🚗", "follow": "nord", "size": 70}]
                    labels = [{"at": quando(frase, "più di un milione"), "text": "OLTRE 1.000.000 VERSO IL CENTRO-NORD", "tag": True, "bg": "red", "xy": [1200, 200], "size": 50}]
                    if "Meno di 590" in frase:
                        fills = [{"geom": "mezzogiorno", "color": "red", "at": 0, "alpha": 0.5}]
                        extra["routes"] = [{"id": "sud", "at": 0.5, "dur": 2.5, "pts": [[9.4, 45.4], [11.0, 44.5], [12.6, 42.6], [14.6, 41.0], [15.8, 39.6]]}]
                        extra["icons"] = [{"at": 0.5, "emoji": "🚗", "follow": "sud", "size": 70}]
                        labels = [{"at": 0.4, "text": "MENO DI 590.000 VERSO SUD", "tag": True, "bg": "blue", "xy": [1300, 200], "size": 54}]
                # storia: mappa antica
                anno = None
                if "Tra il 1876 e il 1900" in frase:
                    anno, terre, ff = "1876 – 1900", ["europe"], [{"geom": "ottocento3", "color": "red", "at": 0.8, "alpha": 0.5}]
                if "Nei primi anni del Novecento" in frase:
                    anno, terre, ff = "1900 – 1920", ["europe"], [{"geom": "sud4", "color": "red", "at": 0.8, "alpha": 0.5}]
                if "dal 1876 al 1976" in frase:
                    anno, terre, ff = "1876 – 1976", ["europe"], [{"geom": gcur, "color": "red", "at": 0.8, "alpha": 0.5}]
                if anno:
                    sc.update({"style": "vintage", "vintage_land": terre, "year": {"at": 0.1, "text": anno, "y": 170, "size": 120}})
                    t = (lon, lat, z - 0.6)
                    if "Tra il 1876 e il 1900" in frase or "Nei primi" in frase:
                        t = (12.6, 42.4, 5.9)
                    sc["camera"] = [[0, t[0] - 0.3, t[1] + 0.2, t[2] - 0.5, 0.6], [0.6, *t, 2.6]]
                    nonlocal_cam[0] = t
                    fills, labels, extra = ff, [], {}
                    if "su otto" in frase:
                        labels = [{"at": quando(frase, "su otto"), "text": "PIEMONTE 13,5%", "lonlat": centro("Piemonte"), "size": 54, "serif": True, "shadow": False, "color": [40, 30, 20]}]
                    if "su cinque era veneto" in frase:
                        labels = [{"at": quando(frase, "su cinque"), "text": "VENETO 17,9%", "lonlat": centro("Veneto"), "size": 54, "serif": True, "shadow": False, "color": [40, 30, 20]}]
                    if "3 milioni di persone" in frase:
                        labels = [{"at": quando(frase, "3 milioni"), "text": "QUASI 3 MILIONI", "xy": [960, 320], "size": 70, "serif": True, "shadow": False, "color": [40, 30, 20]}]
                    if "2 milioni e mezzo" in frase:
                        labels = [{"at": quando(frase, "2 milioni"), "text": "CIRCA 2.500.000", "xy": [960, 320], "size": 70, "serif": True, "shadow": False, "color": [40, 30, 20]}]
                    if "3 milioni e 300 mila" in frase:
                        labels = [{"at": quando(frase, "3 milioni"), "text": "CIRCA 3.300.000", "xy": [960, 320], "size": 70, "serif": True, "shadow": False, "color": [40, 30, 20]}]
                if "Le navi andavano" in frase or "Andavano soprattutto in America Latina" in frase:
                    sc.update({"style": "vintage", "vintage_land": ["mondo"], "year": {"at": 0.1, "text": "1900", "y": 170, "size": 120}})
                    t = (-25.0, 5.0, 2.6)
                    sc["camera"] = [[0, 0.0, 30.0, 3.2, 0.6], [0.6, *t, 3.0]]
                    nonlocal_cam[0] = t
                    dest = [("argentina", "Argentina", [-58.4, -34.6])] if "America Latina" in frase else \
                        [("argentina", "Argentina", [-58.4, -34.6]), ("usa", "Stati Uniti", [-74.0, 40.7])]
                    dest.append(("brazil", "Brasile", [-46.3, -23.9]))
                    fills = [{"geom": g, "color": "red", "at": quando(frase, nm), "alpha": 0.5} for g, nm, _ in dest]
                    extra = {"routes": [{"id": f"nave{i}", "at": 0.8 + 0.4 * i, "dur": 3.0, "pts": [[12.0, 40.5], [5.0, 38.0], [-6.0, 36.0], [-20.0, 25.0], p]}
                                        for i, (_, _, p) in enumerate(dest)],
                             "icons": [{"at": 0.8 + 0.4 * i, "emoji": "🚢", "follow": f"nave{i}", "size": 60} for i in range(len(dest))]}
                    labels = [{"at": quando(frase, nm), "text": nm, "lonlat": p, "dy": -55, "size": 46, "serif": True, "shadow": False, "color": [40, 30, 20]} for _, nm, p in dest]
                if "per cittadini italiani residenti" in frase or "Dopo l'Argentina" in frase:
                    t = (-22.0, 5.0, 3.0)
                    sc["camera"] = [[0, *cam], [0.1, *t, 2.2]]; nonlocal_cam[0] = t
                    fills = [{"geom": "italy", "color": "blue", "at": 0, "alpha": 0.5},
                             {"geom": "brazil", "color": "red", "at": 0.4, "alpha": 0.5},
                             {"geom": "argentina", "color": "red", "at": quando(frase, "Argentina"), "alpha": 0.5},
                             {"geom": "germany", "color": "red", "at": quando(frase, "Germania"), "alpha": 0.5}]
                    labels = [{"at": 0.5, "text": "BRASILE 760.000+", "lonlat": [-50.0, -10.0], "tag": True, "bg": "red", "size": 44},
                              {"at": quando(frase, "Argentina"), "text": "ARGENTINA 1.000.000+", "lonlat": [-64.0, -36.0], "tag": True, "bg": "red", "size": 44},
                              {"at": quando(frase, "Germania"), "text": "GERMANIA 855.000", "lonlat": [10.4, 53.0], "dy": -40, "tag": True, "bg": "red", "size": 44}]
                if "la prima meta" in frase or "Poi Germania" in frase:
                    sc["camera"] = [[0, *cam], [0.1, *EUROPA, 1.8]]; nonlocal_cam[0] = EUROPA
                    poi = "Poi Germania" in frase
                    fills = [{"geom": "italy", "color": "blue", "at": 0, "alpha": 0.5},
                             {"geom": "spain", "color": "red", "at": 0 if poi else quando(frase, "Spagna"), "alpha": 0.55}]
                    labels = [{"at": 0 if poi else quando(frase, "Spagna"), "text": "1ª SPAGNA 13.244", "lonlat": [-3.7, 40.2], "tag": True, "bg": "red", "size": 46}]
                    if poi:
                        fills += [{"geom": "germany", "color": "red", "at": quando(frase, "Germania"), "alpha": 0.45},
                                  {"geom": "switzerland", "color": "red", "at": quando(frase, "Svizzera"), "alpha": 0.45}]
                        labels += [{"at": quando(frase, "Germania"), "text": "2ª GERMANIA 12.560", "lonlat": [10.4, 51.5], "tag": True, "bg": "red", "size": 42},
                                   {"at": quando(frase, "Svizzera"), "text": "3ª SVIZZERA 12.015", "lonlat": [8.2, 46.8], "dy": -10, "tag": True, "bg": "red", "size": 40}]
                if "dove vivono, oggi" in frase:
                    t = (-22.0, 12.0, 3.0)
                    sc["camera"] = [[0, *cam], [0.1, *t, 2.2]]; nonlocal_cam[0] = t
                    fills = [{"geom": "italy", "color": "blue", "at": 0, "alpha": 0.6}]
                    labels = [{"at": quando(frase, "53,1"), "text": "EUROPA 53,1%", "lonlat": [15.0, 50.0], "tag": True, "bg": "blue", "size": 50},
                              {"at": quando(frase, "41,8"), "text": "AMERICHE 41,8%", "lonlat": [-75.0, 5.0], "tag": True, "bg": "red", "size": 50}]
                if "il 44,5%" in frase:
                    vai((13.2, 40.6, 6.2))
                    fills = [{"geom": "mezzogiorno", "color": "blue", "at": 0.3, "alpha": 0.5}]
                    labels = [{"at": quando(frase, "44,5"), "text": "SUD E ISOLE: 44,5%", "tag": True, "bg": "blue", "xy": [1460, 230], "size": 70}]
                if nonlocal_cam[0]:
                    cam = nonlocal_cam[0]
            else:  # LA CARTINA RIBALTATA + CHIUSURA
                tgt = (13.2 + 0.2 * (j % 2), 41.4 - 0.15 * (j % 3), 6.3 + 0.05 * j)
                sc["camera"] = [[0, *cam], [0.1, *tgt, 1.8]]; cam = tgt
                fills = [{"geom": "italy", "color": "blue", "at": 0, "alpha": 0.35}]
                rossi = []
                if "In Calabria" in frase or "In Basilicata" in frase or "Molise" in frase or "lucani" in frase or "piccola regione" in frase:
                    rossi = ["r_calabria"] + (["basilicata"] if ("Basilicata" in frase or "lucani" in frase or "Molise" in frase or "piccola" in frase) else []) + \
                            (["molise"] if ("Molise" in frase or "piccola" in frase) else [])
                    tgt = (15.4, 40.3, 6.9); sc["camera"] = [[0, *cam], [0.1, *tgt, 1.6]]; cam = tgt
                fills += [{"geom": g, "color": "red", "at": 0.2, "alpha": 0.6} for g in rossi]
                if "In media" in frase:
                    labels = [{"at": quando(frase, "11"), "text": "ITALIA: 11 SU 100", "tag": True, "bg": "blue", "xy": [1460, 230], "size": 72}]
                if "In Calabria" in frase:
                    labels = [{"at": quando(frase, "26"), "text": "CALABRIA 26 SU 100", "lonlat": centro("Calabria"), "tag": True, "bg": "red", "size": 46}]
                if "In Basilicata" in frase or "lucani" in frase:
                    labels = [{"at": 0.2, "text": "CALABRIA 26", "lonlat": centro("Calabria"), "tag": True, "bg": "red", "size": 40},
                              {"at": quando(frase, "30") if "30" in frase else 0.3, "text": "BASILICATA 30", "lonlat": CITTA["Matera"], "dy": -60, "tag": True, "bg": "red", "size": 44}]
                    if "lucani" in frase:
                        labels.append({"at": quando(frase, "157"), "text": "157.605", "tag": True, "bg": "red", "xy": [1500, 230], "size": 80})
                if "Molise" in frase:
                    labels = [{"at": 0.2, "text": "CALABRIA 26", "lonlat": centro("Calabria"), "tag": True, "bg": "red", "size": 38},
                              {"at": 0.2, "text": "BASILICATA 30", "lonlat": CITTA["Matera"], "dy": -50, "tag": True, "bg": "red", "size": 38},
                              {"at": quando(frase, "37"), "text": "1° MOLISE: 37 SU 100", "lonlat": CITTA["Campobasso"], "dy": -70, "tag": True, "bg": "red", "size": 54}]
                    extra["rings"] = [{"at": quando(frase, "Molise"), "lonlat": list(CITTA["Campobasso"]), "r": 50, "pulse": True}]
                    extra["sfx"] = [[quando(frase, "37"), "boom", -8]]
                if "piccola regione" in frase:
                    labels = [{"at": quando(frase, "105"), "text": "105.951", "tag": True, "bg": "red", "xy": [1500, 230], "size": 84}]
                if "E tu," in frase:
                    sc.update({"style": "photo", "photos": [foto(*x[:3], ["in", "out"][k % 2]) for k, x in enumerate(FOTO["CHIUSURA"])]})
                    sc.pop("camera", None); S.append(sc); continue
                if "Ci vediamo" in frase:
                    labels = [{"at": 0.3, "text": "IL BEL PAESE", "xy": [960, 170], "size": 92},
                              {"at": 0.8, "text": "L'Italia e il mondo, mappa per mappa", "xy": [960, 270], "size": 46, "serif": True}]
                    fills = [{"geom": "italy", "color": "blue", "at": 0, "alpha": 0.5}]
            if str(n) in ETI:
                labels.append({"at": 0.9 if j else 3.4, "text": ETI[str(n)].lstrip("!"), "tag": True, "bg": "red" if ETI[str(n)].startswith("!") else "blue", "xy": [1460, 360 if j == 0 else 250], "size": 60})
            sc["fills"] = fills
            if labels:
                sc["labels"] = labels
            sc.update(extra)
            S.append(sc)
        if reg:
            svelate.append(reg)
    for sc in S:
        for l in sc.get("labels", []):
            if "xy" in l and l.get("tag"):
                mezza = len(l["text"]) * l["size"] * 0.33 + 30
                l["xy"][0] = int(max(40 + mezza, min(l["xy"][0], 1920 - 40 - mezza)))
    sb = {"format": "16:9", "crf": 21, "maxrate": "4500k", "gap": 0.05, "tail": 1.2, "crossfade": 0.4,
          "fonti": "Fondazione Migrantes, Rapporto Italiani nel Mondo 2026 (dati AIRE al 1/1/2026 e ISTAT 2025)",
          "geoms": geoms, "scenes": S}
    json.dump(sb, open(os.path.join(QUI, "storyboard.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(S), "scene;", sum(1 for s in S if s["style"] == "photo"), "foto;", sum(len(s["text"].split()) for s in S), "parole;",
          f"{sum(len(s['tts'].split()) / 143 * 60 + 0.05 for s in S) / 60:.1f} min stimati")
    if "--elenco" in sys.argv:
        for i, s in enumerate(S, 1):
            print(i, s["style"][:3], "|", s["text"][:110])


if __name__ == "__main__":
    main()
