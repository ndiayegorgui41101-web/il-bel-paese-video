#!/usr/bin/env python3
"""Copione (copione.md) -> storyboard.json per geo_video.py — Qualità della vita 2026 (province).
Una scena = 1-2 frasi. Ogni posizione: scena mappa con capitolo, poi foto e mappe alternate (foto in ogni sezione).
Dati: qv2026_italiaoggi.json (classifica ufficiale ItaliaOggi). Coordinate dei capoluoghi: Wikipedia (30/11/2026).
Uso: python3 genera_storyboard.py  (dalla cartella del lavoro)"""
import json, os, re, sys
QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, "..", "..", "sistema"))
from numeri_it import tts
import geopandas as gpd

COP = open(os.path.join(QUI, "copione.md"), encoding="utf-8").read()
QV = json.load(open(os.path.join(QUI, "qv2026_italiaoggi.json"), encoding="utf-8"))
GEO = {"Bolzano": "Bolzano/Bozen", "Reggio Emilia": "Reggio nell'Emilia", "Aosta": "Valle d'Aosta/Vallée d'Aoste",
       "Pesaro E Urbino": "Pesaro e Urbino"}
SARDEGNA_NUOVE = ["Gallura Nord-Est Sardegna", "Ogliastra", "Medio Campidano", "Sulcis Iglesiente"]  # Sud Sardegna nei confini 2025
PROV = gpd.read_file(os.path.join(QUI, "..", "..", "data", "province.geojson"))


def gname(n):
    return GEO.get(n, n)


def centro(n):
    """punto dentro il poligono della provincia (per le etichette)"""
    g = PROV[PROV.prov_name == gname(n)].geometry.union_all()
    p = g.representative_point()
    return [round(p.x, 3), round(p.y, 3)]


# capoluoghi: coordinate da Wikipedia (it.wikipedia.org, consultata il 30/11/2026)
CITTA = {"Verona": (10.9928, 45.4386), "Monza e della Brianza": (9.2736, 45.5836), "Parma": (10.328, 44.8015),
         "Firenze": (11.2542, 43.7714), "Rimini": (12.5683, 44.0594), "Trento": (11.1167, 46.0667),
         "Padova": (11.8733, 45.4078), "Bologna": (11.3428, 44.4939), "Milano": (9.19, 45.4669),
         "Bolzano": (11.3548, 46.4981), "Taranto": (17.2431, 40.4711), "Crotone": (17.1167, 39.0833),
         "Foggia": (15.5519, 41.4585), "Alessandria": (8.62, 44.9133), "Belluno": (12.2156, 46.1408),
         "Pescara": (14.2142, 42.4643), "Potenza": (15.8, 40.6333), "Torino": (7.6761, 45.0792), "Roma": (12.4828, 41.8931),
         "Genova": (8.9339, 44.4072), "Bari": (16.8667, 41.1253), "Napoli": (14.2486, 40.8358), "Trieste": (13.7703, 45.6503),
         "Benevento": (14.7833, 41.1333), "Catanzaro": (16.5875, 38.91), "Ancona": (13.5167, 43.6167), "Siena": (11.3314, 43.3183)}
# zoom di ogni provincia (CLAUDE.md: provincia 8.5-9.5; Bolzano e Trento sono grandi)
ZOOM = {"Verona": 8.6, "Monza e della Brianza": 9.6, "Parma": 8.6, "Firenze": 8.5, "Rimini": 9.4, "Trento": 8.2,
        "Padova": 8.9, "Bologna": 8.5, "Milano": 9.2, "Bolzano": 7.9}
NOMI = {"VERONA": "Verona", "MONZA E DELLA BRIANZA": "Monza e della Brianza", "PARMA": "Parma", "FIRENZE": "Firenze",
        "RIMINI": "Rimini", "TRENTO": "Trento", "PADOVA": "Padova", "BOLOGNA": "Bologna", "MILANO": "Milano",
        "BOLZANO": "Bolzano"}
BREVE = {"Monza e della Brianza": "Monza e Brianza"}
ITALIA = (12.6, 42.2, 5.75)


def foto(d, n, tag=None, motion="in", fx=0.5, fy=0.5):
    cr = [c for c in json.load(open(os.path.join(QUI, "foto", d, "crediti.json"))) if c["file"].endswith(f"/{n}.jpg")][0]
    x = {"photo": f"foto/{d}/{n}.jpg", "focus": [fx, fy], "motion": motion,
         "credit": f"Foto: {cr['author']} / Wikimedia Commons, {cr['license']} ({cr['url']})"}
    if tag:
        x["tag"] = tag
    return x


def sezioni():
    corpo = COP.split("## INTRO", 1)[1].split("## Controllo dei fatti")[0]
    parti = re.split(r"^## ", "INTRO" + corpo, flags=re.M)
    out = []
    for p in parti:
        righe = p.strip().split("\n")
        titolo = righe[0].strip()
        testo = "\n".join(r for r in righe[1:] if not r.startswith("[VISIVO") and r.strip() != "---")
        frasi = re.split(r"(?<=[.?!])\s+(?=[A-ZÈÉ])", " ".join(testo.split()))
        frasi = [f for f in frasi if f]
        if titolo == "INTRO":
            out.append({"titolo": titolo, "prov": None, "pos": None, "scene": frasi})
            continue
        scene, cur = [], []
        for f in frasi:
            cur.append(f)
            if len(" ".join(cur).split()) >= 14 or len(cur) == 2:
                scene.append(" ".join(cur)); cur = []
        if cur:
            if scene and len(" ".join(cur).split()) < 6:
                scene[-1] += " " + " ".join(cur)
            else:
                scene.append(" ".join(cur))
        m = re.match(r"POSIZIONE (\d+) — (.+)", titolo)
        out.append({"titolo": titolo, "pos": int(m.group(1)) if m else None, "prov": NOMI[m.group(2)] if m else None,
                    "scene": scene})
    return out


AUDIO = {"dur": None}  # durata vera della frase corrente (audio/sNNN.mp3), se c'è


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
    return round(max(0.2, dur(testo) * i / max(len(testo), 1)), 2) if i >= 0 else 0.6


# foto per sezione (scelte guardando le griglie): [cartella, NN, cartellino]
FOTO = {
    "APPENA FUORI DALLA TOP TEN": [("reggioemilia", "01", "Reggio Emilia"), ("bergamo", "01", "Bergamo, Città Alta")],
    "Verona": [("arena", "04", "Verona, Arena", "Arena"), ("verona", "01", "Verona, piazza delle Erbe"), ("arena", "06", "Arena di Verona")],
    "Monza e della Brianza": [("villareale", "06", "Monza, Villa Reale", "Villa Reale"), ("monza", "04", "Duomo di Monza", "Corona")],
    "Parma": [("parma", "03", "Parma, Duomo e Battistero"), ("parma", "01", "Battistero di Parma", "Battistero")],
    "Firenze": [("firenze", "01", "Firenze"), ("pontevecchio", "01", "Ponte Vecchio"), ("pontevecchio", "04", "Firenze, l'Arno")],
    "Rimini": [("tiberio", "01", "Rimini, Ponte di Tiberio"), ("rimini", "01", "Rimini"), ("tiberio", "05", "Ponte di Tiberio")],
    "Trento": [("trento", "06", "Trento, piazza Duomo"), ("buonconsiglio", "02", "Castello del Buonconsiglio"), ("trento", "05", "Trento")],
    "Padova": [("pratovalle", "01", "Padova, Prato della Valle"), ("ortobot", "06", "Orto botanico di Padova", "Orto"),
               ("scrovegni", "06", "Cappella degli Scrovegni", "Scrovegni"), ("pratovalle", "04", "Padova")],
    "Bologna": [("bologna", "01", "Bologna, piazza Maggiore"), ("portici", "01", "Portici di Bologna"),
                ("bologna", "05", "Bologna")],
    "Milano": [("galleria", "01", "Milano, piazza del Duomo"), ("milano", "01", "Duomo di Milano"), ("galleria", "05", "Galleria Vittorio Emanuele II")],
    "Bolzano": [("bolzano", "01", "Bolzano, piazza Walther"), ("dolomiti", "01", "Dolomiti, le Odle"), ("dolomiti", "02", "Val di Funes"),
                ("museoarch", "01", "Museo archeologico dell'Alto Adige"), ("duomobz", "01", "Duomo di Bolzano")],
    "E IL RESTO D'ITALIA? + CHIUSURA": [("belluno", "01", "Belluno"), ("taranto", "01", "Taranto")],
}
# scene da forzare su mappa o su foto (parole della frase)
MAPPA = ["Tredicesima Pordenone", "Il Veneto, con Padova", "L'ultima, per i reati", "Con Trento, quinta", "La prima provincia del Sud",
         "Bari è sessantottesima", "Parma è la prima delle tre", "Un anno fa era quinta", "Scrivilo nei commenti", "E le 21 province"]
FOTO_SI = ["Dal 1982", "Battistero", "E il salto più grande", "Corona Ferrea"]
ETI = {}  # scena (numero 1-based) -> etichette scritte a mano, da etichette.json


def main():
    if os.path.exists(os.path.join(QUI, "scelta_foto.json")):
        FOTO.update({k: [tuple(x) for x in v] for k, v in json.load(open(os.path.join(QUI, "scelta_foto.json"))).items()})
    ETI.update(json.load(open(os.path.join(QUI, "etichette.json"), encoding="utf-8")) if os.path.exists(os.path.join(QUI, "etichette.json")) else {})
    buone = [gname(x["nome"]) for x in QV if x["ranking"]["Generale"] <= 60]
    scarse = [gname(x["nome"]) for x in QV if x["ranking"]["Generale"] > 60 and x["nome"] != "Sud Sardegna"] + SARDEGNA_NUOVE
    geoms = {"italy": {"country": "Italy"}, "buone": {"province": buone}, "scarse": {"province": scarse},
             "fondo3": {"province": ["Taranto", "Crotone", "Foggia"]},
             "nordest": {"region": ["Veneto", "Friuli-Venezia Giulia", "Trentino-Alto Adige/Südtirol", "Emilia-Romagna"]},
             "fuori": {"province": [gname(n) for n in ("Reggio Emilia", "Forlì-Cesena", "Pordenone", "Bergamo", "Brescia")]},
             "top10": {"province": [gname(x["nome"]) for x in QV[:10]]},
             "reati_citta": {"province": ["Milano", "Firenze", "Roma", "Bologna"]}, "trieste": {"province": ["Trieste"]},
             "belluno": {"province": ["Belluno"]}, "potenza": {"province": ["Potenza"]}, "p_taranto": {"province": ["Taranto"]}}
    for n in CITTA:
        if n in ZOOM:
            geoms["p_" + n.split()[0].lower()] = {"province": [gname(n)]}
    S = []
    cam = ITALIA
    sezs = sezioni()
    for sez in sezs:
        prov, tit = sez["prov"], sez["titolo"]
        fl = FOTO.get(prov or tit, [])
        fi = 0
        usate = set()
        for j, frase in enumerate(sez["scene"]):
            sc = {"text": frase, "tts": tts(frase)}
            n = len(S) + 1
            AUDIO["dur"] = dur_audio(n)
            d = dur(sc["tts"])
            # ---------------------------------------------------------------- INTRO (fast pace, esperimento: si parte dal fondo)
            if tit == "INTRO":
                if frase.startswith("Centosette"):  # dallo spazio all'Italia, le province si accendono
                    sc.update({"style": "satellite", "camera": [[0, 12.6, 44.0, 3.4], [0.05, *ITALIA, 1.2]],
                               "fills": [{"geom": "buone", "color": "blue", "at": 0.6, "alpha": 0.45},
                                         {"geom": "scarse", "color": "blue", "at": 0.9, "alpha": 0.45}],
                               "labels": [{"at": 0.5, "text": "107 PROVINCE", "tag": True, "bg": "blue", "xy": [1460, 230], "size": 78}],
                               "sfx": [[0.05, "riser", -8]]})
                    cam = ITALIA
                elif frase.startswith("Nove"):
                    sc.update({"style": "photo", "photos": [foto("pratovalle", "01", "Padova"), foto("tiberio", "01", "Rimini", "out"),
                                                            foto("bologna", "05", "Bologna"), foto("arena", "04", "Verona", "out")],
                               "labels": [{"at": 0.3, "text": "9 AMBITI", "tag": True, "bg": "red", "xy": [1460, 230], "size": 78}]})
                elif frase.startswith("Ogni anno"):
                    sc.update({"style": "photo", "photos": [foto("firenze", "02", "Firenze"), foto("trento", "06", "Trento", "out"),
                                                            foto("parma", "03", "Parma"), foto("reggioemilia", "01", "Reggio Emilia", "out"),
                                                            foto("bergamo", "03", "Bergamo")],
                               "labels": [{"at": 0.6, "text": "QUALITÀ DELLA VITA 2026", "tag": True, "bg": "blue", "xy": [960, 200], "size": 70}]})
                elif "dal fondo" in frase or "Taranto" in frase or "Crotone" in frase:  # il fondo della classifica
                    tgt = (16.3, 40.3, 6.9) if "dal fondo" in frase else (16.5, 40.2, 7.2) if "Taranto" in frase else (16.3, 40.5, 7.0)
                    sc.update({"style": "satellite", "camera": [[0, *cam], [0.05, *tgt, 1.0]],
                               "fills": [{"geom": "scarse", "color": "red", "at": 0, "alpha": 0.25}]})
                    if "Taranto" in frase:
                        sc["fills"].append({"geom": "p_taranto", "color": "red", "at": quando(frase, "Taranto"), "alpha": 0.7})
                        sc["rings"] = [{"at": quando(frase, "Taranto"), "lonlat": list(CITTA["Taranto"]), "r": 50, "pulse": True}]
                        sc["labels"] = [{"at": quando(frase, "Taranto"), "text": "107ª TARANTO", "tag": True, "bg": "red", "lonlat": list(CITTA["Taranto"]), "dy": -70, "size": 50}]
                        sc["sfx"] = [[quando(frase, "Taranto"), "boom", -8]]
                    if "Crotone" in frase:
                        sc["fills"].append({"geom": "fondo3", "color": "red", "at": 0, "alpha": 0.7})
                        sc["labels"] = [{"at": 0.2, "text": "107ª TARANTO", "tag": True, "bg": "red", "lonlat": list(CITTA["Taranto"]), "dy": -70, "size": 42},
                                        {"at": quando(frase, "Crotone"), "text": "106ª CROTONE", "tag": True, "bg": "red", "lonlat": list(CITTA["Crotone"]), "dy": -60, "size": 42},
                                        {"at": quando(frase, "Foggia"), "text": "105ª FOGGIA", "tag": True, "bg": "red", "lonlat": list(CITTA["Foggia"]), "dy": -60, "size": 42}]
                    cam = tgt
                elif "60" in frase:  # l'Italia divisa: 60 blu, 47 rosse
                    sc.update({"style": "satellite", "camera": [[0, *cam], [0.05, *ITALIA, 1.3]],
                               "fills": [{"geom": "buone", "color": "blue", "at": quando(frase, "60"), "alpha": 0.55},
                                         {"geom": "scarse", "color": "red", "at": 0, "alpha": 0.55}],
                               "labels": [{"at": quando(frase, "60"), "text": "60 SU 107", "tag": True, "bg": "blue", "xy": [1460, 230], "size": 84},
                                          {"at": quando(frase, "buona"), "text": "BUONA O ACCETTABILE", "tag": True, "bg": "blue", "xy": [1460, 350], "size": 52}]})
                    cam = ITALIA
                elif "in cima" in frase:  # chi c'è in cima? (senza svelarlo)
                    tgt = (11.0, 45.6, 6.4)
                    sc.update({"style": "satellite", "camera": [[0, *cam], [0.05, *tgt, 1.0]],
                               "fills": [{"geom": "buone", "color": "blue", "at": 0, "alpha": 0.4}],
                               "icons": [{"at": 0.5, "emoji": "❓", "lonlat": [10.6, 46.5], "size": 130}],
                               "sfx": [[0.5, "ding", -6]]})
                    cam = tgt
                elif "primo posto" in frase:
                    sc.update({"style": "photo", "photos": [foto("milano", "04", "Milano"), foto("buonconsiglio", "02", "Trento", "out"),
                                                            foto("scrovegni", "02", "Padova"), foto("parma", "01", "Parma", "out")],
                               "labels": [{"at": quando(frase, "nuovo"), "text": "NUOVO 1° POSTO", "tag": True, "bg": "blue", "xy": [1460, 230], "size": 72}]})
                else:  # "Oggi vediamo le dieci province": la top ten si accende, senza nomi
                    tgt = (11.0, 45.2, 6.7)
                    sc.update({"style": "satellite", "camera": [[0, *cam], [0.05, *tgt, 1.6]],
                               "fills": [{"geom": "top10", "color": "blue", "at": 0.6, "alpha": 0.6}],
                               "labels": [{"at": quando(frase, "dieci"), "text": "TOP 10", "tag": True, "bg": "blue", "xy": [1500, 230], "size": 96}],
                               "sfx": [[quando(frase, "dieci"), "boom", -8]]})
                    cam = tgt
                sc.setdefault("fills", [])
                S.append(sc); continue
            # ---------------------------------------------------------------- foto (una scena su due)
            usa_foto = fl and j % 2 == 1
            if any(k in frase for k in MAPPA):
                usa_foto = False
            if any(k in frase for k in FOTO_SI):
                usa_foto = True
            if frase.startswith("E tu, in quale provincia"):  # chiusura: le dieci città in fila
                sc.update({"style": "photo", "photos": [foto("bolzano", "01", "Bolzano"), foto("milano", "02", "Milano", "out"),
                                                        foto("bologna", "01", "Bologna"), foto("pratovalle", "04", "Padova", "out"),
                                                        foto("trento", "05", "Trento")]})
                S.append(sc); continue
            if frase.startswith("E le altre grandi città"):  # Torino e Roma in foto, con la posizione
                sc.update({"style": "photo", "photos": [foto("torino", "01", "Torino"), foto("roma", "02", "Roma", "out")],
                           "labels": [{"at": quando(frase, "Torino"), "text": "26ª TORINO", "tag": True, "bg": "blue", "xy": [1480, 230], "size": 66},
                                      {"at": quando(frase, "Roma"), "text": "30ª ROMA", "tag": True, "bg": "blue", "xy": [1480, 340], "size": 66},
                                      {"at": quando(frase, "Genova"), "text": "52ª GENOVA", "tag": True, "bg": "blue", "xy": [1480, 450], "size": 66}]})
                S.append(sc); continue
            if frase.startswith("Tutto intorno ci sono le Dolomiti"):  # Dolomiti + Ötzi: due foto
                sc.update({"style": "photo", "photos": [foto("dolomiti2", "06", "Dolomiti"),
                                                        foto("museoarch", "04", "Museo archeologico dell'Alto Adige", "out")]})
                S.append(sc); continue
            if usa_foto:
                libere = [x for x in fl if (x[0], x[1]) not in usate] or fl
                scelta = next((x for x in libere if len(x) > 3 and x[3] in frase), None) or libere[0]
                usate.add((scelta[0], scelta[1])); fi += 1
                dd, nn, tag = scelta[:3]
                sc.update({"style": "photo", **foto(dd, nn, tag, ["in", "out"][len(S) % 2])})
                if str(n) in ETI:
                    sc["labels"] = [{"at": 0.8, "text": ETI[str(n)].lstrip("!"), "tag": True, "bg": "red" if ETI[str(n)].startswith("!") else "blue", "xy": [1480, 260], "size": 66}]
                    sc["sfx"] = [[0.8, "ding", -8]]
                S.append(sc); continue
            # ---------------------------------------------------------------- mappe
            sc["style"] = "satellite"
            fills, labels, extra = [], [], {}
            if prov:
                g = "p_" + prov.split()[0].lower()
                lon, lat = centro(prov)
                z = ZOOM[prov]
                tgt = (lon + (0.12 if j % 4 == 2 else -0.08 if j else 0), lat + (0.05 if j % 2 == 0 and j else 0), z + 0.25 * (j % 3))
                fills.append({"geom": g, "color": "blue", "at": 0.5 if j == 0 else 0, "alpha": 0.5})
                if j == 0:
                    sc["chapter"] = f"Posizione {sez['pos']}"; sc["chapter_sub"] = BREVE.get(prov, prov)
                    sc["camera"] = [[0, *cam], [0.1, *tgt, 1.8]]
                    labels.append({"at": 3.0, "text": BREVE.get(prov, prov).upper(), "lonlat": [lon, lat], "size": 66})
                    extra["rings"] = [{"at": 2.6, "lonlat": list(CITTA[prov]), "r": 40, "pulse": True}]
                    extra["icons"] = [{"at": 2.4, "emoji": "📍", "lonlat": list(CITTA[prov]), "size": 80}]
                else:
                    sc["camera"] = [[0, *cam], [0.1, *tgt, 1.4]]
                cam = tgt
                # scene speciali
                if prov == "Trento" and "1545" in frase:
                    sc.update({"style": "vintage", "vintage_land": ["europe"], "year": {"at": 0.15, "text": "1545", "y": 170, "size": 130}})
                    sc["camera"] = [[0, 11.1, 46.1, 7.0, 0.6], [2.0, 11.12, 46.07, 7.8, 2.5]]
                    fills = []; extra = {"dots": [{"at": 1.2, "lonlat": list(CITTA["Trento"]), "color": "red"}]}
                    labels = [{"at": 1.4, "text": "Trento", "lonlat": list(CITTA["Trento"]), "dy": -60, "size": 56, "serif": True, "shadow": False, "color": [40, 30, 20]}]
                    cam = (11.12, 46.07, 7.8)
                if prov == "Bologna" and "1088" in frase:
                    sc.update({"style": "vintage", "vintage_land": ["europe"], "year": {"at": 0.15, "text": "1088", "y": 170, "size": 130}})
                    sc["camera"] = [[0, 11.3, 44.6, 7.0, 0.6], [2.0, 11.34, 44.5, 8.0, 2.5]]
                    fills = []; extra = {"dots": [{"at": 1.2, "lonlat": list(CITTA["Bologna"]), "color": "red"}]}
                    labels = [{"at": 1.4, "text": "Bologna", "lonlat": list(CITTA["Bologna"]), "dy": -60, "size": 56, "serif": True, "shadow": False, "color": [40, 30, 20]}]
                    cam = (11.34, 44.5, 8.0)
                if prov == "Padova" and "Nord-Est" in frase:
                    sc["camera"] = [[0, *cam], [0.1, 11.6, 45.6, 6.9, 1.6]]; cam = (11.6, 45.6, 6.9)
                    fills = [{"geom": "nordest", "color": "blue", "at": quando(frase, "Nord-Est"), "alpha": 0.5}]
                    labels = [{"at": quando(frase, "22"), "text": "NORD-EST: 22 SU 22", "tag": True, "bg": "blue", "xy": [1460, 230], "size": 70}]
                if prov == "Milano" and ("Firenze" in frase or "Trieste" in frase):
                    sc["camera"] = [[0, *cam], [0.1, 11.6, 43.6, 6.6, 1.6]]; cam = (11.6, 43.6, 6.6)
                    fills = [{"geom": "reati_citta", "color": "red", "at": 0.5, "alpha": 0.55}]
                    if "Trieste" in frase:
                        fills.append({"geom": "potenza", "color": "blue", "at": quando(frase, "Potenza"), "alpha": 0.6})
                        fills.append({"geom": "trieste", "color": "red", "at": quando(frase, "Trieste"), "alpha": 0.7})
                        sc["camera"] = [[0, *cam], [0.1, 13.6, 42.6, 6.5, 1.4]]; cam = (13.6, 42.6, 6.5)
                        labels = [{"at": quando(frase, "Trieste"), "text": "TRIESTE 107ª", "tag": True, "bg": "red", "lonlat": list(CITTA["Trieste"]), "dy": -60, "size": 44},
                                  {"at": quando(frase, "Potenza"), "text": "POTENZA 1ª", "tag": True, "bg": "blue", "lonlat": list(CITTA["Potenza"]), "dy": -60, "size": 48}]
                    else:
                        labels = [{"at": 0.5, "text": "REATI E SICUREZZA", "tag": True, "bg": "red", "xy": [1460, 200], "size": 56},
                                  {"at": 0.6, "text": "106ª", "lonlat": list(CITTA["Milano"]), "dy": -50, "tag": True, "bg": "red", "size": 40},
                                  {"at": quando(frase, "Firenze"), "text": "105ª", "lonlat": list(CITTA["Firenze"]), "dy": -50, "tag": True, "bg": "red", "size": 40},
                                  {"at": quando(frase, "Roma"), "text": "104ª", "lonlat": list(CITTA["Roma"]), "dy": -50, "tag": True, "bg": "red", "size": 40},
                                  {"at": quando(frase, "Bologna"), "text": "103ª", "lonlat": list(CITTA["Bologna"]), "dy": -50, "tag": True, "bg": "red", "size": 40}]
                if prov == "Bolzano" and "Trentino" in frase:
                    fills.append({"geom": "p_trento", "color": "blue", "at": 0.6, "alpha": 0.5})
                    sc["camera"] = [[0, *cam], [0.1, 11.4, 46.4, 7.6, 1.4]]; cam = (11.4, 46.4, 7.6)
            elif tit.startswith("APPENA"):
                tgt = (10.6 + 0.3 * j, 45.3, 6.9 + 0.1 * j)
                sc["camera"] = [[0, *cam], [0.1, *tgt, 1.6]]; cam = tgt
                fills = [{"geom": "fuori", "color": "red", "at": 0.4, "alpha": 0.5}]
                for k, (nm, rk) in enumerate([("Reggio Emilia", 11), ("Forlì-Cesena", 12), ("Pordenone", 13), ("Bergamo", 14), ("Brescia", 15)]):
                    if nm.split("-")[0] in frase or nm in frase:
                        labels.append({"at": quando(frase, nm.split("-")[0]), "text": f"{rk}ª {nm.upper()}", "lonlat": centro(nm), "tag": True, "bg": "red", "size": 40,
                                       "dy": {"Bergamo": -70, "Brescia": 60}.get(nm, 0), "dx": {"Bergamo": -60, "Brescia": 60}.get(nm, 0)})
            else:  # resto d'Italia e chiusura
                tgt = (12.4 + 0.3 * (j % 2), 42.3 - 0.2 * (j % 3), 6.15 + 0.05 * j)
                sc["camera"] = [[0, *cam], [0.1, *tgt, 1.8]]; cam = tgt
                fills = [{"geom": "buone", "color": "blue", "at": 0, "alpha": 0.45}, {"geom": "scarse", "color": "red", "at": 0, "alpha": 0.45}]
                if "Pescara" in frase:
                    labels = [{"at": quando(frase, "Pescara"), "text": "58ª PESCARA", "lonlat": list(CITTA["Pescara"]), "dy": -60, "tag": True, "bg": "blue", "size": 44},
                              {"at": quando(frase, "Alessandria"), "text": "72ª ALESSANDRIA", "lonlat": list(CITTA["Alessandria"]), "dy": -60, "tag": True, "bg": "red", "size": 44}]
                for nm, rk, col in [("Torino", 26, "blue"), ("Roma", 30, "blue"), ("Genova", 52, "blue"), ("Bari", 68, "red"), ("Napoli", 98, "red")]:
                    if nm in frase and "grandi città" in frase or nm in frase and "Bari è" in frase:
                        labels.append({"at": quando(frase, nm), "text": f"{rk}ª {nm.upper()}", "lonlat": list(CITTA[nm]), "dy": 55 if nm in ("Napoli", "Roma") else -55, "tag": True, "bg": col, "size": 42})
                if "Potenza è prima" in frase:
                    labels = [{"at": quando(frase, "Potenza"), "text": "POTENZA: REATI 1ª", "lonlat": list(CITTA["Potenza"]), "dy": -60, "tag": True, "bg": "blue", "size": 40},
                              {"at": quando(frase, "Benevento"), "text": "BENEVENTO: SICUREZZA SOCIALE 1ª", "lonlat": list(CITTA["Benevento"]), "dy": -130, "tag": True, "bg": "blue", "size": 36},
                              {"at": quando(frase, "Catanzaro"), "text": "CATANZARO: SALUTE 3ª", "lonlat": list(CITTA["Catanzaro"]), "dy": -60, "tag": True, "bg": "blue", "size": 40}]
                    sc["camera"] = [[0, *cam], [0.1, 15.6, 40.4, 6.9, 1.6]]; cam = (15.6, 40.4, 6.9)
                if "21 province" in frase:
                    fills = [{"geom": "buone", "color": "blue", "at": 0, "alpha": 0.3}, {"geom": "scarse", "color": "red", "at": 0, "alpha": 0.6}]
                    labels = [{"at": quando(frase, "21"), "text": "21 INSUFFICIENTI: TUTTE AL SUD", "tag": True, "bg": "red", "xy": [1340, 200], "size": 54}]
                if "Belluno" in frase:
                    sc["camera"] = [[0, *cam], [0.1, 12.2, 46.2, 8.0, 1.6]]; cam = (12.2, 46.2, 8.0)
                    fills = [{"geom": "belluno", "color": "blue", "at": 0.4, "alpha": 0.55}]
                    labels = [{"at": quando(frase, "ventinove"), "text": "+29 POSIZIONI", "tag": True, "bg": "blue", "xy": [1460, 230], "size": 76}]
                    extra["rings"] = [{"at": 0.8, "lonlat": list(CITTA["Belluno"]), "r": 40, "pulse": True}]
                if "Ci vediamo" in frase:
                    labels = [{"at": quando(frase, "Ci vediamo"), "text": "IL BEL PAESE", "xy": [960, 170], "size": 92},
                              {"at": quando(frase, "Ci vediamo") + 0.5, "text": "L'Italia e il mondo, mappa per mappa", "xy": [960, 270], "size": 46, "serif": True}]
            if str(n) in ETI:
                labels.append({"at": 0.9 if j else 3.4, "text": ETI[str(n)].lstrip("!"), "tag": True, "bg": "red" if ETI[str(n)].startswith("!") else "blue", "xy": [1460, 250], "size": 66})
            sc["fills"] = fills
            if labels:
                sc["labels"] = labels
            sc.update(extra)
            S.append(sc)
    for sc in S:
        for l in sc.get("labels", []):
            if "xy" in l and l.get("tag"):
                mezza = len(l["text"]) * l["size"] * 0.33 + 30
                l["xy"][0] = int(min(l["xy"][0], 1920 - 40 - mezza))
    sb = {"format": "16:9", "crf": 21, "maxrate": "4500k", "gap": 0.05, "tail": 1.2, "crossfade": 0.4,
          "fonti": "ItaliaOggi / Ital Communications con l'Università La Sapienza, Qualità della vita 2026 (28ª edizione)",
          "geoms": geoms, "scenes": S}
    json.dump(sb, open(os.path.join(QUI, "storyboard.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(S), "scene;", sum(1 for s in S if s["style"] == "photo"), "foto;", sum(len(s["text"].split()) for s in S), "parole;",
          f"{sum(len(s['tts'].split()) / 143 * 60 + 0.05 for s in S) / 60:.1f} min stimati")
    if "--elenco" in sys.argv:
        for i, s in enumerate(S, 1):
            print(i, s["style"][:3], "|", s["text"][:110])


if __name__ == "__main__":
    main()
