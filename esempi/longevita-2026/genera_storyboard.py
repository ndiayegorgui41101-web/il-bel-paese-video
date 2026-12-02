#!/usr/bin/env python3
"""Copione (copione.md) -> storyboard.json per geo_video.py — Le regioni d'Europa dove si vive più a lungo (Eurostat 2024).
Una scena = 1-2 frasi. Ogni regione: scena mappa con capitolo, poi foto e mappe alternate (foto in ogni sezione).
Regioni NUTS 2 con la geometria {"nuts": [...]} (GISCO, NUTS 2021). Italia sempre blu, regioni estere rosse.
Le regioni già svelate restano colorate in chiaro: la cartina d'Europa si riempie posizione dopo posizione.
Coordinate delle città: Wikipedia (it; en per Madrid e Stoccolma, dove la voce italiana dà il centro del comune), 2/12/2026.
Uso: python3 genera_storyboard.py [--elenco]  (dalla cartella del lavoro)"""
import json, os, re, sys, subprocess
QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, "..", "..", "sistema"))
from numeri_it import tts
import geopandas as gpd

COP = open(os.path.join(QUI, "copione.md"), encoding="utf-8").read()
NUTS = gpd.read_file(os.path.join(QUI, "..", "..", "data", "nuts2.geojson"))

# sezione del copione -> (codice NUTS, valore 2024, nome sulla mappa, città col pin, zoom)
REG = {"SVIZZERA CENTRALE": ("CH06", "84,6", "SVIZZERA CENTRALE", "Lucerna", 8.2),
       "REGIONE DEL LEMANO": ("CH01", "84,6", "REGIONE DEL LEMANO", "Ginevra", 7.9),
       "ÎLE-DE-FRANCE": ("FR10", "84,6", "ÎLE-DE-FRANCE", "Parigi", 8.0),
       "VENETO": ("ITH3", "84,6", "VENETO", "Venezia", 7.6),
       "NAVARRA": ("ES22", "84,7", "NAVARRA", "Pamplona", 8.0),
       "PAESI BASCHI": ("ES21", "84,7", "PAESI BASCHI", "Bilbao", 8.3),
       "CASTIGLIA E LEÓN": ("ES41", "84,8", "CASTIGLIA E LEÓN", "Valladolid", 6.9),
       "STOCCOLMA": ("SE11", "85", "STOCCOLMA", "Stoccolma", 7.8),
       "TRENTO": ("ITH2", "85", "TRENTO", "Trento", 8.4),
       "BOLZANO": ("ITH1", "85", "ALTO ADIGE", "Bolzano", 8.3),
       "CANTON TICINO": ("CH07", "85,2", "TICINO", "Bellinzona", 8.6),
       "COMUNITÀ DI MADRID": ("ES30", "85,7", "MADRID", "Madrid", 8.2)}
# Wikipedia (lavoro/2026-12-02/wiki/coords.json; Madrid e Stoccolma da en.wikipedia)
CITTA = {"Lucerna": (8.305833, 47.051944), "Ginevra": (6.15, 46.2), "Losanna": (6.6335, 46.519833), "Parigi": (2.351944, 48.856667),
         "Venezia": (12.331944, 45.439722), "Pamplona": (-1.65, 42.8167), "Bilbao": (-2.933334, 43.266667),
         "San Sebastián": (-1.9856, 43.3215), "Valladolid": (-4.728561, 41.651981), "Burgos": (-3.683333, 42.333333),
         "Segovia": (-4.1667, 40.95), "Stoccolma": (18.068611, 59.329444), "Trento": (11.116667, 46.066667),
         "Bolzano": (11.35478, 46.498113), "Bellinzona": (9.023809, 46.195555), "Lugano": (8.95, 46.0),
         "Madrid": (-3.7033, 40.4169), "Vidin": (22.878, 43.9861)}
ITALIA = (12.6, 42.0, 5.75)
EUROPA = (8.0, 48.5, 4.3)
ALPI = (8.8, 46.4, 6.4)
NOMI_IT = {"ITC4": "LOMBARDIA", "ITI3": "MARCHE", "ITH5": "EMILIA-ROMAGNA", "ITH4": "FRIULI-VENEZIA GIULIA", "ITI1": "TOSCANA",
           "ITI2": "UMBRIA", "ITF3": "CAMPANIA"}
TOP12 = [v[0] for v in REG.values()]
SUB = {"SVIZZERA CENTRALE": "Svizzera centrale", "REGIONE DEL LEMANO": "Regione del Lemano", "ÎLE-DE-FRANCE": "Île-de-France",
       "VENETO": "Veneto", "NAVARRA": "Navarra", "PAESI BASCHI": "Paesi Baschi", "CASTIGLIA E LEÓN": "Castiglia e León",
       "STOCCOLMA": "Stoccolma", "TRENTO": "Provincia di Trento", "BOLZANO": "Provincia di Bolzano", "CANTON TICINO": "Canton Ticino",
       "COMUNITÀ DI MADRID": "Comunità di Madrid"}
TOP30_IT = ["ITH1", "ITH2", "ITH3", "ITC4", "ITI3", "ITH5", "ITH4", "ITI1", "ITI2"]


def centro(code):
    p = NUTS[NUTS.NUTS_ID == code].geometry.union_all().representative_point()
    return [round(p.x, 3), round(p.y, 3)]


def colore(code):
    return "blue" if code.startswith("IT") else "red"


def foto(d, n, tag=None, motion="in", fx=0.5, fy=0.5):
    cr = [c for c in json.load(open(os.path.join(QUI, "foto", d, "crediti.json"))) if c["file"].endswith(f"/{n}.jpg")][0]
    x = {"photo": f"foto/{d}/{n}.jpg", "focus": [fx, fy], "motion": motion,
         "credit": f"Foto: {cr['author']} / Wikimedia Commons, {cr['license']} ({cr['url']})"}
    if tag:
        x["tag"] = tag
    return x


STACCA = ["Ma sulla cartina", "Eurostat ha appena", "Tre sono italiane", "La prima è", "Le donne arrivano", "A Ginevra", "Anche qui la speranza",
          "Con più di 12", "È la prima regione", "Rispetto al 2019", "Le donne venete", "Il capoluogo è Pamplona", "Ma le donne",
          "Bilbao", "Nel 2019 la speranza", "È la comunità", "Burgos", "E qui troviamo", "Gli uomini, invece", "La prima delle tre",
          "La città sorge", "Ed è la città dei premi", "E qui c'è un altro", "Nel 2019 la regione", "Dal mar Baltico", "Per Eurostat",
          "Una volta Trento", "Le donne trentine", "E poco più in alto", "Qui le lingue", "E a Bolzano", "Nel 2019 la provincia",
          "Quindi, se guardiamo", "Eppure", "Secondo posto", "È l'unico cantone", "Il capoluogo è Bellinzona", "Con circa 359", "Gli uomini ticinesi",
          "Tra la prima", "E al primo posto", "Ed è anche una", "Ricordi", "Ma la strada", "Nel 2020, l'anno", "Poi, anno dopo",
          "Le regioni italiane, però", "Poi l'Emilia", "Anche la Lombardia", "In tutto, tra", "Ricapitolando", "E l'Italia nel",
          "E da Nord a Sud", "In fondo alla", "E tu,", "Ci vediamo", "Salendo verso", "E la quarta", "Settimo posto", "Poco più a nord-ovest",
          "Sesto posto", "E ora il podio", "Spostandoci a ovest", "Partiamo dal", "Oggi vediamo", "Da Venezia", "È una regione piccola",
          "Il capoluogo è Valladolid", "Ed è anche la regione francese", "Le donne, a 87", "Gli uomini arrivano a 83,1", "È una regione che cresce",
          "Sono tre cantoni", "La città più grande è Lucerna", "Ognuna ha"]


def sezioni():
    corpo = COP.split("## INTRO", 1)[1].split("## Controllo dei fatti")[0]
    parti = re.split(r"^## ", "INTRO" + corpo, flags=re.M)
    out = []
    for p in parti:
        righe = p.strip().split("\n")
        titolo = righe[0].strip()
        testo = "\n".join(r for r in righe[1:] if not r.startswith("[VISIVO") and r.strip() != "---")
        frasi = [f for f in re.split(r"(?<=[.?!])\s+(?=[A-ZÈÉÖ])", " ".join(testo.split())) if f]
        scene, cur = [], []
        for f in frasi:
            if cur and any(f.startswith(k) for k in STACCA):
                scene.append(" ".join(cur)); cur = []
            cur.append(f)
            if len(" ".join(cur).split()) >= 22 or len(cur) == 2:
                scene.append(" ".join(cur)); cur = []
        if cur:
            if scene and len(" ".join(cur).split()) < 5:
                scene[-1] += " " + " ".join(cur)
            else:
                scene.append(" ".join(cur))
        m = re.match(r"POSIZIONE (\d+) — (.+)", titolo)
        out.append({"titolo": titolo, "pos": int(m.group(1)) if m else None, "reg": m.group(2) if m else None, "scene": scene})
    return out


AUDIO = {"dur": None}


def dur(testo):
    return AUDIO["dur"] or len(testo.split()) / 143 * 60


def dur_audio(n):
    f = os.path.join(QUI, "audio", f"s{n:03d}.mp3")
    if not os.path.exists(f):
        return None
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                capture_output=True, text=True).stdout)


def quando(testo, parola):
    """secondo in cui la voce dice la parola (proporzione sul testo per la voce); se la parola manca: errore"""
    i = testo.find(parola)
    if i < 0:
        raise SystemExit(f"etichetta '{parola}' non trovata nella frase: {testo}")
    pre = tts(testo[:i])
    return round(max(0.2, dur(tts(testo)) * len(pre) / max(len(tts(testo)), 1)), 2)


def tag(at, text, bg, xy=(1460, 230), size=70):
    return {"at": at, "text": text, "tag": True, "bg": bg, "xy": list(xy), "size": size}


# etichette per frase: parola chiave della frase -> [(testo etichetta, parola che la fa comparire)]
ETI = {
    "Le donne arrivano a 86,5 anni, gli uomini a 82,7": [("DONNE 86,5", "86,5"), ("UOMINI 82,7", "82,7")],
    "Nel 2019 era di 84,2": [("2019: 84,2", "84,2"), ("2024: 84,6", "salita")],
    "più di un milione e 750 mila": [("1.757.000 ABITANTI", "un milione")],
    "Con più di 12 milioni": [("12.549.000 ABITANTI", "12 milioni")],
    "ancora provvisorio": [("84,6 (PROVVISORIO)", "84,6")],
    "Le donne arrivano a 87 anni, gli uomini a 82,1": [("DONNE 87", "87"), ("UOMINI 82,1", "82,1")],
    "da 84 anni a 84,6": [("2019: 84", "da 84"), ("2024: 84,6", "a 84,6")],
    "Le donne venete": [("DONNE 86,5", "86,5"), ("UOMINI 82,5", "82,5")],
    "circa 684 mila": [("684.000 ABITANTI", "684")],
    "Ma le donne, in Navarra": [("DONNE 87,3", "87,3"), ("ITALIA, DONNE: 85,7", "85,7")],
    "2 milioni e 240 mila": [("2.242.000 ABITANTI", "2 milioni")],
    "Nel 2019 la speranza di vita era di 84 anni": [("2019: 84", "84 anni"), ("2024: 84,7", "sette decimi")],
    "proprio come in Navarra": [("DONNE 87,3", "87,3"), ("UOMINI 82", "82")],
    "circa 2 milioni e 400": [("2.401.000 ABITANTI", "2 milioni")],
    "le donne arrivano a 87,4": [("DONNE 87,4", "87,4"), ("2ª IN EUROPA", "solo una")],
    "Gli uomini, invece, si fermano": [("UOMINI 82,1", "82,1")],
    "gli uomini arrivano a 83,5": [("UOMINI 83,5", "83,5"), ("1° IN EUROPA", "più alto")],
    "Nel 2019 la regione era a 83,8": [("2019: 83,8", "83,8"), ("+1,2 ANNI", "un anno")],
    "Ognuna ha poco più": [("546.000 ABITANTI", "mezzo milione")],
    "Le donne trentine": [("DONNE 87,2", "87,2"), ("1ª IN ITALIA", "Nessun")],
    "Nel 2019 la provincia era a 84,2": [("2019: 84,2", "84,2"), ("2024: 85", "raggiunto")],
    "Con circa 359": [("359.000 ABITANTI", "359")],
    "Gli uomini ticinesi": [("UOMINI 83,3", "83,3"), ("2° IN EUROPA", "solo a")],
    "Le donne, a 87 anni. E rispetto": [("DONNE 87", "87"), ("2019: 84,7", "84,7")],
    "Ed è anche una delle più grandi": [("7.114.000 ABITANTI", "7 milioni")],
    "Gli uomini arrivano a 83,1": [("UOMINI 83,1", "83,1")],
    "Nel 2020, l'anno": [("2020: 82,3", "82,3"), ("−2,8 ANNI", "quasi tre")],
    "Poi, anno dopo anno": [("2024: 85,7", "85,7")],
    "Ed è la città dei premi": [("PREMI NOBEL · 10 DICEMBRE", "Nobel")],
    "le donne madrilene": [("DONNE 87,9", "87,9"), ("1ª IN EUROPA", "87,9")],
    "Ma la strada": [("2019: 85,1", "85,1")],
    "Gli uomini, a 82,8": [("UOMINI 82,8", "82,8")],
    "Anche la Lombardia": [("LOMBARDIA 2020: 81,5", "81,5"), ("LOMBARDIA 2024: 84,4", "84,4")],
}


def main():
    FOTO = {k: [tuple(x) for x in v] for k, v in json.load(open(os.path.join(QUI, "scelta_foto.json"), encoding="utf-8")).items()}
    geoms = {"italy": {"country": "Italy"}, "spain": {"country": "Spain"}, "sweden": {"country": "Sweden"},
             "switzerland": {"country": "Switzerland"}, "france": {"country": "France"},
             "top12_it": {"nuts": [c for c in TOP12 if c.startswith("IT")]}, "top12_x": {"nuts": [c for c in TOP12 if not c.startswith("IT")]},
             "top30_it": {"nuts": TOP30_IT}, "bg31": {"nuts": ["BG31"]}}
    for c in TOP12 + list(NOMI_IT):
        geoms["n_" + c] = {"nuts": [c]}
    S = []
    cam = EUROPA
    svelate = []
    for sez in sezioni():
        tit = sez["titolo"]
        info = REG.get(sez["reg"]) if sez["reg"] else None
        fl = FOTO.get(sez["reg"] or tit, [])
        usate = set()
        for j, frase in enumerate(sez["scene"]):
            sc = {"text": frase, "tts": tts(frase)}
            n = len(S) + 1
            AUDIO["dur"] = dur_audio(n)
            prima = [{"geom": "n_" + c, "color": colore(c), "at": 0, "alpha": 0.25} for c in svelate if not info or c != info[0]]
            # ------------------------------------------------------------ INTRO (fast pace)
            if tit == "INTRO":
                if frase.startswith("Ottantuno"):
                    sc.update({"style": "satellite", "camera": [[0, 10.0, 48.0, 2.6], [0.05, *EUROPA, 1.6]],
                               "fills": [{"geom": "italy", "color": "blue", "at": 1.0, "alpha": 0.5}],
                               "labels": [tag(quando(frase, "speranza"), "81,5 ANNI", "blue", (1500, 220), 96),
                                          tag(quando(frase, "Unione"), "MEDIA UE · NATI NEL 2024", "blue", (1500, 350), 46)],
                               "sfx": [[0.05, "riser", -8]]})
                    cam = EUROPA
                elif frase.startswith("Ma sulla cartina"):
                    sc.update({"style": "photo", "photos": [foto(*FOTO["INTRO"][k][:3], motion=["in", "out"][k % 2]) for k in range(4)],
                               "labels": [tag(quando(frase, "quasi dodici"), "QUASI 12 ANNI DI DIFFERENZA", "red", (960, 200), 60)]})
                elif frase.startswith("Eurostat"):
                    t = (10.0, 49.0, 4.0)
                    sc.update({"style": "satellite", "camera": [[0, *cam], [0.1, *t, 2.5]],
                               "fills": [{"geom": "italy", "color": "blue", "at": quando(frase, "il nostro Paese"), "alpha": 0.55}],
                               "labels": [tag(quando(frase, "267"), "267 REGIONI", "blue", (1500, 220), 90)],
                               "sfx": [[quando(frase, "267"), "coin", -8]]})
                    cam = t
                elif frase.startswith("Oggi vediamo"):
                    t = (6.0, 47.5, 4.5)
                    sc.update({"style": "satellite", "camera": [[0, *cam], [0.1, *t, 2.0]],
                               "fills": [{"geom": "top12_x", "color": "red", "at": quando(frase, "dodici"), "alpha": 0.6},
                                         {"geom": "top12_it", "color": "blue", "at": quando(frase, "dodici"), "alpha": 0.65}],
                               "labels": [tag(quando(frase, "dodici"), "TOP 12", "blue", (1560, 220), 96)],
                               "sfx": [[quando(frase, "dodici"), "boom", -8]]})
                    cam = t
                else:  # "Tre sono italiane..." : le Alpi, punto interrogativo
                    sc.update({"style": "satellite", "camera": [[0, *cam], [0.1, *ALPI, 2.0]],
                               "fills": [{"geom": "top12_it", "color": "blue", "at": 0.3, "alpha": 0.6}],
                               "labels": [tag(quando(frase, "Tre"), "3 ITALIANE", "blue", (1500, 220), 80)],
                               "icons": [{"at": quando(frase, "una regione"), "emoji": "❓", "lonlat": [8.9, 46.3], "size": 110}],
                               "sfx": [[quando(frase, "una regione"), "ding", -6]]})
                    cam = ALPI
                S.append(sc); continue
            # ------------------------------------------------------------ foto (una scena su due nelle posizioni)
            forza = [x for x in fl if len(x) > 3 and x[3] and x[3] in frase]
            usa_foto = bool(fl) and (j % 2 == 1 or bool(forza))
            if any(k in frase for k in ETI) and not forza:
                usa_foto = False  # le frasi con i numeri vanno sulla mappa
            if "Una volta Trento" in frase or "Nel 2020" in frase or "Ma la strada" in frase or "È la comunità autonoma" in frase or "Ricapitolando" in frase or "E l'Italia" in frase or "In fondo alla" in frase \
                    or "Ci vediamo" in frase or "Le regioni italiane" in frase or "Poi l'Emilia" in frase or "In tutto, tra" in frase:
                usa_foto = False
            if usa_foto or frase.startswith("E tu,"):
                if frase.startswith("E tu,"):
                    sc.update({"style": "photo", "photos": [foto(*x[:3], motion=["in", "out"][k % 2]) for k, x in enumerate(FOTO["CHIUSURA"][:4])]})
                    usate.update((x[0], x[1]) for x in FOTO["CHIUSURA"][:4])
                    S.append(sc); continue
                # foto libere: non già usate e non riservate a una frase precisa (prima la stessa foto usciva due volte di fila)
                libere = [x for x in fl if (x[0], x[1]) not in usate and not (len(x) > 3 and x[3])] or \
                         [x for x in fl if (x[0], x[1]) not in usate] or fl
                if len(forza) > 1:  # due luoghi nella stessa frase: montaggio veloce
                    sc.update({"style": "photo", "photos": [foto(*x[:3], motion=["in", "out"][k % 2]) for k, x in enumerate(forza)]})
                    usate.update((x[0], x[1]) for x in forza)
                else:
                    scelta = (forza[0] if forza else None) or libere[0]
                    usate.add((scelta[0], scelta[1]))
                    sc.update({"style": "photo", **foto(*scelta[:3], ["in", "out"][len(S) % 2])})
                lab = [tag(quando(frase, p), t, colore(info[0]) if info else "blue", (1460, 220 + 130 * i), 62)
                       for k, v in ETI.items() if k in frase for i, (t, p) in enumerate(v)]
                if lab:
                    sc["labels"] = lab; sc["sfx"] = [[lab[-1]["at"], "ding", -9]]
                S.append(sc); continue
            # ------------------------------------------------------------ mappe
            sc["style"] = "satellite"
            fills, labels, extra = list(prima), [], {}
            if info:
                code, val, nome, citta, z = info
                lon, lat = centro(code)
                col = colore(code)
                tgt = (lon + (0.12 if j % 4 == 2 else -0.08 if j else 0), lat + (0.05 if j % 2 == 0 and j else 0), z + 0.25 * (j % 3))
                fills.append({"geom": "n_" + code, "color": col, "at": 0.5 if j == 0 else 0, "alpha": 0.55})
                if j == 0:
                    sc["chapter"] = f"Posizione {sez['pos']}"
                    sc["chapter_sub"] = SUB[sez["reg"]]
                    # dal quadro d'Europa alla regione: prima si allarga, poi si scende
                    sc["camera"] = [[0, *cam], [0.1, (cam[0] + lon) / 2, (cam[1] + lat) / 2, min(cam[2], z) - 1.6, 1.0], [1.2, *tgt, 1.4]]
                    labels.append({"at": 2.6, "text": nome, "lonlat": [lon, lat], "dy": 115, "size": 60})
                    c = CITTA[citta]
                    extra["icons"] = [{"at": 2.2, "emoji": "📍", "lonlat": list(c), "size": 70}]
                    extra["rings"] = [{"at": 2.4, "lonlat": list(c), "r": 40, "pulse": True}]
                    w = val if val in frase else val.split(",")[0]
                    labels.append(tag(max(2.0, quando(frase, w) + 0.2) if w in frase else 2.0, f"{val} ANNI", col, (1500, 220), 88))
                    extra["sfx"] = [[labels[-1]["at"], "coin", -8]]
                else:
                    sc["camera"] = [[0, *cam], [0.1, *tgt, 1.6]]
                cam = tgt
                if "Una volta Trento" in frase:
                    t = (11.1, 46.1, 8.6)
                    sc.update({"style": "vintage", "vintage_land": ["europe"], "year": {"at": 0.1, "text": "1545 – 1563", "y": 170, "size": 120}})
                    sc["camera"] = [[0, 11.0, 46.3, 7.6, 0.6], [0.6, *t, 3.0]]
                    fills = [{"geom": "n_ITH2", "color": "red", "at": 0.8, "alpha": 0.45}]
                    labels = [{"at": quando(frase, "Concilio"), "text": "CONCILIO DI TRENTO", "lonlat": list(CITTA["Trento"]), "dy": -70,
                               "size": 54, "serif": True, "shadow": False, "color": [40, 30, 20]}]
                    extra = {"icons": [{"at": quando(frase, "Concilio"), "emoji": "⛪", "lonlat": list(CITTA["Trento"]), "size": 70}]}
                    cam = t
                if "Trentino-Alto Adige tutto insieme" in frase:
                    t = (11.3, 46.4, 7.6)
                    sc["camera"] = [[0, *cam], [0.1, *t, 1.6]]; cam = t
                    fills.append({"geom": "top12_it", "color": "blue", "at": quando(frase, "tutto insieme"), "alpha": 0.6})
                    labels.append(tag(quando(frase, "più a lungo"), "1ª IN ITALIA", "blue"))
                if "Ma la strada" in frase or "Nel 2020" in frase or "Poi, anno dopo" in frase:
                    t = (-3.75 + 0.05 * (j % 2), 40.5, 8.3 + 0.15 * (j % 2))
                    sc["camera"] = [[0, *cam], [0.1, *t, 1.6]]; cam = t
                    if "Nel 2020" in frase:
                        extra["sfx"] = [[quando(frase, "82,3"), "boom", -8]]
            else:  # LE ALTRE REGIONI ITALIANE + CHIUSURA
                if "Le regioni italiane, però" in frase or "Poi l'Emilia" in frase or "Anche la Lombardia" in frase:
                    t = (11.4, 44.2, 6.6) if "Anche la Lombardia" not in frase else (9.7, 45.6, 7.5)
                    sc["camera"] = [[0, *cam], [0.1, *t, 1.8]]; cam = t
                    fills = [{"geom": "top12_it", "color": "blue", "at": 0, "alpha": 0.25}]
                    if "Anche la Lombardia" in frase:
                        fills.append({"geom": "n_ITC4", "color": "blue", "at": 0.2, "alpha": 0.55})
                        labels = [tag(quando(frase, "81,5"), "2020: 81,5", "red"), tag(quando(frase, "84,4"), "2024: 84,4", "blue", (1460, 360))]
                    else:
                        voci = [("ITC4", "Lombardia", "84,4"), ("ITI3", "Marche", "84,4")] if "Le regioni" in frase else \
                               [("ITH5", "Emilia", "84,3"), ("ITH4", "Friuli", "84,2"), ("ITI1", "Toscana", "84,2"), ("ITI2", "Umbria", "84,1")]
                        if "Poi l'Emilia" in frase:
                            fills += [{"geom": "n_ITC4", "color": "blue", "at": 0, "alpha": 0.4}, {"geom": "n_ITI3", "color": "blue", "at": 0, "alpha": 0.4}]
                        for c, parola, v in voci:
                            a = quando(frase, parola)
                            fills.append({"geom": "n_" + c, "color": "blue", "at": a, "alpha": 0.6})
                            labels.append({"at": a, "text": f"{NOMI_IT[c]} {v}", "lonlat": centro(c), "tag": True, "bg": "blue", "size": 34})
                        if "Le regioni" in frase:
                            labels.append(tag(quando(frase, "tredicesimo"), "13° POSTO", "blue", (1560, 200), 70))
                elif "In tutto, tra" in frase:
                    t = ITALIA
                    sc["camera"] = [[0, *cam], [0.1, *t, 1.8]]; cam = t
                    fills = [{"geom": "top30_it", "color": "blue", "at": quando(frase, "9"), "alpha": 0.6}]
                    labels = [tag(quando(frase, "9"), "9 NELLE PRIME 30", "blue", (1460, 220), 76)]
                    extra["sfx"] = [[quando(frase, "9"), "boom", -8]]
                elif "Ricapitolando" in frase:
                    t = (4.0, 47.0, 4.9)
                    sc["camera"] = [[0, *cam], [0.1, *t, 2.0]]; cam = t
                    fills = [{"geom": "n_" + c, "color": colore(c), "at": 0, "alpha": 0.65} for c in TOP12]
                    labels = [{"at": quando(frase, "quattro"), "text": "SPAGNA 4", "lonlat": [-4.5, 40.0], "tag": True, "bg": "red", "size": 40},
                              {"at": quando(frase, "tre svizzere"), "text": "SVIZZERA 3", "lonlat": [7.0, 47.6], "dy": -60, "tag": True, "bg": "red", "size": 40},
                              {"at": quando(frase, "tre italiane"), "text": "ITALIA 3", "lonlat": [12.5, 45.0], "dy": 60, "tag": True, "bg": "blue", "size": 40},
                              {"at": quando(frase, "svedese"), "text": "SVEZIA 1", "lonlat": [17.0, 58.6], "tag": True, "bg": "red", "size": 40},
                              {"at": quando(frase, "francese"), "text": "FRANCIA 1", "lonlat": [2.4, 49.5], "dy": -50, "tag": True, "bg": "red", "size": 40}]
                elif "E l'Italia" in frase:
                    t = (7.0, 50.5, 4.2)
                    sc["camera"] = [[0, *cam], [0.1, *t, 2.0]]; cam = t
                    fills = [{"geom": "italy", "color": "blue", "at": 0, "alpha": 0.55},
                             {"geom": "spain", "color": "red", "at": quando(frase, "Spagna"), "alpha": 0.5},
                             {"geom": "sweden", "color": "red", "at": quando(frase, "Svezia"), "alpha": 0.5}]
                    labels = [{"at": quando(frase, "83,7"), "text": "ITALIA 83,7", "lonlat": [17.0, 41.0], "dy": 50, "tag": True, "bg": "blue", "size": 44},
                              {"at": quando(frase, "Spagna"), "text": "SPAGNA 84", "lonlat": [-4.0, 39.5], "tag": True, "bg": "red", "size": 44},
                              {"at": quando(frase, "Svezia"), "text": "SVEZIA 83,8", "lonlat": [15.5, 61.5], "tag": True, "bg": "red", "size": 44}]
                elif "E da Nord a Sud" in frase:
                    t = (12.8, 41.9, 5.9)
                    sc["camera"] = [[0, *cam], [0.1, *t, 1.8]]; cam = t
                    fills = [{"geom": "italy", "color": "blue", "at": 0.2, "alpha": 0.55},
                             {"geom": "n_ITF3", "color": "blue", "at": quando(frase, "Campania"), "alpha": 0.75}]
                    labels = [tag(0.6, "TUTTE SOPRA 81,5", "blue", (1460, 220), 70),
                              {"at": quando(frase, "Campania"), "text": "CAMPANIA 82", "lonlat": centro("ITF3"), "dy": -50, "tag": True, "bg": "blue", "size": 44}]
                elif "In fondo alla" in frase:
                    lon, lat = centro("BG31")
                    t = (lon, lat, 7.0)
                    sc["camera"] = [[0, *cam], [0.1, 18.0, 44.0, 5.2, 1.0], [1.2, *t, 1.4]]; cam = t
                    fills = [{"geom": "bg31", "color": "red", "at": 1.6, "alpha": 0.6}]
                    labels = [tag(quando(frase, "73,9"), "73,9 ANNI", "red", (1500, 220), 88),
                              {"at": 2.2, "text": "BULGARIA, NORD-OVEST", "lonlat": [lon, lat], "dy": 115, "size": 50}]
                    extra["sfx"] = [[quando(frase, "73,9"), "boom", -8]]
                elif "Ci vediamo" in frase:
                    t = (12.4, 42.2, 5.6)
                    sc["camera"] = [[0, *cam], [0.1, *t, 2.0]]; cam = t
                    fills = [{"geom": "italy", "color": "blue", "at": 0, "alpha": 0.5}]
                    labels = [{"at": 0.3, "text": "IL BEL PAESE", "xy": [960, 170], "size": 92},
                              {"at": 0.8, "text": "L'Italia e il mondo, mappa per mappa", "xy": [960, 270], "size": 46, "serif": True}]
            for k, v in ETI.items():
                if k in frase and sc["style"] != "vintage":
                    for i, (txt, parola) in enumerate(v):
                        col = colore(info[0]) if info else "blue"
                        if txt.startswith(("ITALIA", "1ª IN ITALIA")):
                            col = "blue"
                        labels.append(tag(quando(frase, parola), txt, col, (1460, 220 + 130 * i + (130 if sc.get("chapter") else 0)), 62))
                    if "sfx" not in extra:
                        extra["sfx"] = [[labels[-1]["at"], "ding", -9]]
            sc["fills"] = fills
            if labels:
                sc["labels"] = labels
            sc.update(extra)
            S.append(sc)
        if info:
            svelate.append(info[0])
    for sc in S:
        for l in sc.get("labels", []):
            if "xy" in l and l.get("tag"):
                mezza = len(l["text"]) * l["size"] * 0.33 + 30
                l["xy"][0] = int(max(40 + mezza, min(l["xy"][0], 1920 - 40 - mezza)))
    sb = {"format": "16:9", "crf": 21, "maxrate": "4500k", "gap": 0.05, "tail": 1.2, "crossfade": 0.4,
          "fonti": "Eurostat, speranza di vita alla nascita per regione NUTS 2 (demo_r_mlifexp, anno 2024, aggiornata il 13/11/2026)",
          "geoms": geoms, "scenes": S}
    json.dump(sb, open(os.path.join(QUI, "storyboard.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(S), "scene;", sum(1 for s in S if s["style"] == "photo"), "foto;", sum(len(s["text"].split()) for s in S), "parole;",
          f"{sum(len(s['tts'].split()) / 143 * 60 + 0.05 for s in S) / 60:.1f} min stimati")
    if "--elenco" in sys.argv:
        for i, s in enumerate(S, 1):
            print(i, s["style"][:3], s.get("chapter_sub", ""), "|", s["text"][:100], "|", [l["text"] for l in s.get("labels", [])])


if __name__ == "__main__":
    main()
