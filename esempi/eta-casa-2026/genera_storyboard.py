#!/usr/bin/env python3
"""A che età si lascia casa in Europa (Eurostat yth_demo_030 e ilc_lvps08, 2025) -> storyboard.json + copione.md
Una scena = 1-2 frasi. Ogni scena è scritta qui (contenuto) con il suo visivo (mappa, stradale, antica, foto).
Età media di uscita dalla casa dei genitori: Eurostat yth_demo_030 (aggiornata il 16/4/2026, dati 2025).
Giovani che vivono con i genitori: Eurostat ilc_lvps08 (aggiornata il 20/10/2026). Padoa-Schioppa e capitali: Wikipedia it.
Colori: Italia sempre blu; il Paese della posizione in rosso, quelli già svelati in beige.
Uso: python3 genera_storyboard.py [--elenco]"""
import json, os, re, sys, subprocess
QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, "..", "..", "sistema"))
from numeri_it import tts

# coordinate (lon, lat) da Wikipedia it (wiki/coords.json, 4/12/2026); Madrid e Amsterdam da Wikidata (la voce it arrotonda)
P = {"lubiana": (14.5083, 46.0555), "trieste": (13.770278, 45.650278), "lisbona": (-9.139016, 38.708042), "sarajevo": (18.413056, 43.856389),
     "ancona": (13.516667, 43.616667), "belgrado": (20.456944, 44.817778), "madrid": (-3.7033, 40.4169), "roma": (12.482778, 41.893056),
     "skopje": (21.431667, 41.996111), "atene": (23.728056, 37.984167), "bratislava": (17.109722, 48.143889), "vienna": (16.3725, 48.208333),
     "zagabria": (15.9775, 45.813056), "helsinki": (24.9375, 60.170833)}
# coordinate: Wikipedia it (Lubiana, Trieste, Ancona, Vienna, Roma, Helsinki), en.wikipedia (Zagabria, Atene, Bratislava, Skopje, Belgrado, Sarajevo, Madrid), Wikidata Q597 (Lisbona), 9/12/2026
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
    i = testo.find(parola)
    if i < 0:
        raise SystemExit(f"etichetta '{parola}' non trovata nella frase: {testo}")
    pre = tts(testo[:i])
    return round(max(0.2, dur(tts(testo)) * len(pre) / max(len(tts(testo)), 1)), 2)


def T(at, text, bg, xy=(1460, 220), size=70):
    return {"at": at, "text": text, "tag": True, "bg": bg, "xy": list(xy), "size": size}


def L(at, text, p, dy=0, size=46, **k):
    d = {"at": at, "text": text, "lonlat": list(P[p]) if isinstance(p, str) else list(p), "dy": dy, "size": size}
    d.update(k)
    return d


def pin(at, p, size=70):
    return {"at": at, "emoji": "📍", "lonlat": list(P[p]) if isinstance(p, str) else list(p), "size": size}


def ring(at, p, r=40):
    return {"at": at, "lonlat": list(P[p]) if isinstance(p, str) else list(p), "r": r, "pulse": True}


def quando_k(w):
    return ("Q", w)


def F(geom, color, at=0.0, alpha=0.5):
    return {"geom": geom, "color": color, "at": at, "alpha": alpha}


FOTO = json.load(open(os.path.join(QUI, "scelta_foto.json"), encoding="utf-8")) if os.path.exists(os.path.join(QUI, "scelta_foto.json")) else {}


def foto(key, motion="in"):
    d, n, tg = FOTO[key][:3]
    fx, fy = (FOTO[key][3] if len(FOTO[key]) > 3 else [0.5, 0.5])
    cr = [c for c in json.load(open(os.path.join(QUI, "foto", d, "crediti.json"))) if c["file"].endswith(f"/{n}.jpg")][0]
    x = {"photo": f"foto/{d}/{n}.jpg", "focus": [fx, fy], "motion": motion,
         "credit": f"Foto: {cr['author']} / Wikimedia Commons, {cr['license']}"}
    if tg:
        x["tag"] = tg
    return x



# ---------------------------------------------------------------- copione: (sezione, frase, visivo)
C = []


def S(sez, frase, **v):
    C.append((sez, frase, v))


EU = (14, 48, 4.3)

# INTRO — ESPERIMENTO 09/12: leva del titolo "domanda" (il resto come la scelta di base)
S("INTRO", "C'è un momento che in ogni famiglia si ricorda: il giorno in cui un figlio prende le valigie e va a vivere per conto suo.",
  foto=["intro1", "intro2", "intro3", "intro4"])
S("INTRO", "In Finlandia succede, in media, a ventun anni. Ma in una parte d'Europa si arriva ben oltre i trenta.",
  map=(14, 50, 4.0), start=(20, 30, 2.4), fills=[F("italy", "blue", 0.6, 0.6), F("finland", "red", "Finlandia", 0.55)],
  labels=[("T", "ventun", "FINLANDIA: 21 ANNI", "red", (1500, 220), 80), ("T", "trenta", "OLTRE I 30?", "orange", (1500, 340), 90)],
  sfx=[["riser", 0.05, -8], ["boom", "trenta", -8]], icons=[("🧳", "Finlandia", (25.5, 63.5), 90)])
S("INTRO", "Oggi vediamo i dieci Paesi d'Europa dove i giovani lasciano la casa dei genitori più tardi, dal decimo al primo.",
  map=(16, 47, 4.4), fills=[F("italy", "blue", 0, 0.6)], pins_all=True,
  labels=[("T", "dieci Paesi", "TOP 10", "blue", (1560, 220), 110)], sfx=[["boom", "dieci Paesi", -8]])
S("INTRO", "I numeri sono quelli di Eurostat, aggiornati ad aprile 2026, e riguardano il 2025. Mancano il Regno Unito e il Montenegro, che da qualche anno non comunicano il dato.",
  map=(6, 50, 4.4), fills=[F("italy", "blue", 0, 0.6), F("uk", "tan", "Regno Unito", 0.6), F("montenegro", "tan", "Montenegro", 0.8)],
  labels=[("T", "Eurostat", "EUROSTAT 2025", "blue", (1500, 220), 80)])
S("INTRO", "E l'Italia? In questa classifica c'è. Vediamo a che punto.",
  map=(12.5, 42.6, 5.6), start=(12, 47, 4.4), fills=[F("italy", "blue", 0, 0.65)], icons=[("❓", "Italia", (12.5, 42.6), 110)])

# 10 SLOVENIA E PORTOGALLO
S("10", "Decimo posto, a pari merito, due Paesi lontanissimi tra loro. Il primo è appena oltre il confine di Trieste: la Slovenia.",
  map=(14.8, 46.1, 7.4), start=EU, chapter=("Posizione 10", "Slovenia e Portogallo"),
  fills=[F("italy", "blue", 0, 0.5), F("slovenia", "red", "Slovenia")], pins=["lubiana"], sfx=[["ding", "Slovenia", -8]])
S("10", "Qui i giovani escono di casa in media a 28,8 anni. I ragazzi a trenta anni, le ragazze a 27,5.",
  map=(14.9, 46.1, 7.8), fills=[F("slovenia", "red")],
  labels=[("T", "28,8", "28,8 ANNI", "red", (1500, 220), 96), ("T", "ragazzi", "UOMINI 30,0", "blue", (1500, 340), 64), ("T", "ragazze", "DONNE 27,5", "orange", (1500, 440), 64)],
  icons=[("🏠", "casa", (14.6, 46.3), 90)])
S("10", "Lubiana, la capitale, è a circa settantatré chilometri da Trieste in linea d'aria.",
  map=(14.15, 45.85, 8.6), start=(14.5, 46.05, 10.0), fills=[F("italy", "blue", 0, 0.5), F("slovenia", "red", 0, 0.4)],
  labels=[("L", "Trieste", "TRIESTE", "trieste", -60, 44), ("L", "Lubiana", "LUBIANA", "lubiana", -60, 44), ("T", "settantatré", "≈ 73 KM", "blue", (1500, 220), 90)],
  pins=["trieste"], routes=[("ts", "Lubiana", [list((13.770278, 45.650278)), list((14.5083, 46.0555))])])
S("10", "E secondo Eurostat, in Slovenia quattro giovani su dieci tra i venticinque e i trentaquattro anni vivono ancora con mamma e papà.",
  foto=["lubiana"], labels=[("T", "quattro", "25-34 ANNI: 39,9% A CASA", "red", (1460, 220), 60)])
S("10", "E qui l'età è cresciuta: nel 2020 era di 27,5 anni. In cinque anni è salita di oltre un anno.",
  map=(14.9, 46.1, 7.6), start=(14.9, 46.1, 8.0), fills=[F("slovenia", "red", 0, 0.5)], labels=[("T", "27,5", "2020: 27,5 ANNI", "orange", (1500, 220), 72)], icons=[("📈", "salita", (15.3, 46.4), 90)])
S("10", "Spostandoci all'altro capo del continente, stesso risultato per il Portogallo: 28,8 anni.",
  map=(-8.2, 39.6, 6.4), start=(4, 44, 4.6), fills=[F("italy", "blue", 0, 0.5), F("slovenia", "tan", 0, 0.35), F("portugal", "red", "Portogallo")],
  labels=[("T", "28,8", "28,8 ANNI", "red", (1500, 220), 96)], pins=["lisbona"], sfx=[["coin", "28,8", -8]])
S("10", "Qui la differenza tra uomini e donne è più piccola: 29,6 anni per i ragazzi, 28,1 per le ragazze.",
  map=(-8.0, 39.6, 6.7), fills=[F("portugal", "red")],
  labels=[("T", "29,6", "UOMINI 29,6", "blue", (1500, 220), 70), ("T", "28,1", "DONNE 28,1", "orange", (1500, 330), 70)])
S("10", "Nel 2021, anno di pandemia, l'età media in Portogallo era salita fino a 33,3 anni. Oggi è tornata al livello del 2014.",
  foto=["lisbona"], labels=[("T", "33,3", "2021: 33,3 ANNI", "orange", (1500, 220), 76)])
S("10", "E in Portogallo oltre quattro giovani su dieci tra i venticinque e i trentaquattro anni abitano con i genitori.",
  map=(-9.139, 38.708, 11.0), start=(-8.6, 39.2, 7.0), labels=[("L", "Portogallo", "LISBONA", "lisbona", -60, 46), ("T", "quattro", "25-34 ANNI: 42,1%", "red", (1500, 220), 66)],
  pins=["lisbona"])
S("10", "E se contiamo tutti i giovani tra i diciotto e i trentaquattro anni, in Portogallo vive con i genitori il sessantuno per cento.",
  foto=["lisbona2"], labels=[("T", "sessantuno", "18-34 ANNI: 61%", "red", (1500, 220), 76)])

# 8 BOSNIA
S("8", "Torniamo nei Balcani. Ottavo posto: la Bosnia ed Erzegovina, con 29,5 anni.",
  map=(17.8, 44.2, 7.2), start=(-5, 42, 4.4), chapter=("Posizione 8", "Bosnia ed Erzegovina"),
  fills=[F("italy", "blue", 0, 0.5), F("portugal", "tan", 0, 0.3), F("slovenia", "tan", 0, 0.3), F("bosnia", "red", 1.8)],
  labels=[("T", "29,5", "29,5 ANNI", "red", (1500, 350), 96)], pins=["sarajevo"], sfx=[["coin", "29,5", -8]])
S("8", "Qui la distanza tra ragazzi e ragazze è di quattro anni: gli uomini escono di casa a 31,4 anni, le donne a 27,4.",
  map=(17.9, 44.1, 7.5), fills=[F("bosnia", "red")],
  labels=[("T", "31,4", "UOMINI 31,4", "blue", (1500, 220), 70), ("T", "27,4", "DONNE 27,4", "orange", (1500, 330), 70)], icons=[("👨‍👩‍👦", "ragazzi", (17.0, 44.8), 90)])
S("8", "La Bosnia comunica questo dato a Eurostat solo dal 2021, e da allora l'età è rimasta quasi ferma, sempre intorno ai ventinove anni e mezzo.",
  foto=["sarajevo"], labels=[("T", "2021", "DATI DAL 2021", "orange", (1500, 220), 70)])
S("8", "E Sarajevo, la capitale, è a circa quattrocento chilometri da Ancona, dall'altra parte dell'Adriatico.",
  map=(15.9, 43.8, 6.6), start=(18.4, 43.86, 8.5), fills=[F("italy", "blue", 0, 0.5), F("bosnia", "red", 0, 0.45)],
  labels=[("L", "Ancona", "ANCONA", "ancona", -60, 44), ("L", "Sarajevo", "SARAJEVO", "sarajevo", -60, 44), ("T", "quattrocento", "≈ 400 KM", "blue", (1500, 220), 90)],
  pins=["ancona"], routes=[("sa", "Sarajevo", [list((13.5167, 43.6167)), list((18.413056, 43.856389))])])

# 7 SERBIA
S("7", "Poco più a est, settimo posto: la Serbia, con 30,1 anni.",
  map=(20.8, 44.1, 6.9), start=(18.4, 44.0, 7.0), chapter=("Posizione 7", "Serbia"),
  fills=[F("italy", "blue", 0, 0.5), F("bosnia", "tan", 0, 0.3), F("serbia", "red", 1.8)],
  labels=[("T", "30,1", "30,1 ANNI", "red", (1500, 350), 96)], pins=["belgrado"], sfx=[["coin", "30,1", -8]])
S("7", "I ragazzi serbi lasciano casa a trentadue anni, le ragazze a 28,2.",
  map=(20.9, 44.0, 7.2), fills=[F("serbia", "red")],
  labels=[("T", "trentadue", "UOMINI 32,0", "blue", (1500, 220), 70), ("T", "28,2", "DONNE 28,2", "orange", (1500, 330), 70)])
S("7", "Ma in Serbia la tendenza va al contrario: nel 2018 l'età media era di 31,3 anni. In sette anni è scesa di oltre un anno.",
  vintage=(20.8, 44.1, 6.6, ["v_serbia", "v_bosnia", "v_croatia", "v_hungary", "v_romania"]), year="2018",
  labels=[("Lv", "Serbia", "SERBIA", (20.8, 44.3), 0, 60), ("T", "31,3", "2018: 31,3 ANNI", "orange", (1500, 350), 70)])
S("7", "Oggi in Serbia vive con i genitori il 52,5 per cento dei giovani tra i venticinque e i trentaquattro anni: più della metà. E tra i diciotto e i trentaquattro anni, il 67,3 per cento.",
  foto=["belgrado"], labels=[("T", "52,5", "25-34 ANNI: 52,5%", "red", (1500, 220), 72)])
S("7", "E Belgrado, la capitale, sorge dove la Sava si getta nel Danubio.",
  map=(20.4569, 44.8178, 11.6), start=(20.7, 44.3, 7.4), street=True,
  labels=[("L", "Belgrado", "BELGRADO", "belgrado", -70, 46), ("L", "Danubio", "DANUBIO", (20.47, 44.835), 40, 36)], pins=["belgrado"])

# 5 SPAGNA E ITALIA
S("5", "E adesso, quinto posto a pari merito. Il primo dei due Paesi è la Spagna, con 30,2 anni.",
  map=(-3.7, 40.2, 5.9), start=(18, 44, 4.6), chapter=("Posizione 5", "Spagna e..."),
  fills=[F("italy", "blue", 0, 0.5), F("serbia", "tan", 0, 0.3), F("spain", "red", 1.8)],
  labels=[("T", "30,2", "30,2 ANNI", "red", (1500, 350), 96)], pins=["madrid"], sfx=[["coin", "30,2", -8]])
S("5", "In Spagna i ragazzi escono di casa a 30,8 anni, le ragazze a 29,6.",
  map=(-3.5, 40.2, 6.2), fills=[F("spain", "red")],
  labels=[("T", "30,8", "UOMINI 30,8", "blue", (1500, 220), 70), ("T", "29,6", "DONNE 29,6", "orange", (1500, 330), 70)])
S("5", "Una volta i numeri erano diversi: nel 2014 in Spagna viveva con i genitori il 39,6 per cento dei giovani tra i venticinque e i trentaquattro anni.",
  vintage=(-3.7, 40.2, 5.8, ["v_spain", "v_portugal", "v_france"]), year="2014",
  labels=[("Lv", "Spagna", "SPAGNA", (-3.7, 40.4), 0, 60), ("T", "39,6", "2014: 39,6%", "orange", (1500, 350), 76)])
S("5", "Nel 2025 sono diventati il 50,2 per cento: uno su due.",
  foto=["madrid"], labels=[("T", "50,2", "2025: 50,2%", "red", (1500, 220), 80)], sfx=[["boom", "uno su due", -8]])
S("5", "E anche l'età di uscita è salita: da 29,1 anni nel 2014 a 30,2 oggi.",
  map=(-3.6, 40.3, 6.0), start=(-3.6, 40.3, 6.4), fills=[F("spain", "red", 0, 0.5)], labels=[("T", "29,1", "2014: 29,1", "orange", (1500, 220), 72), ("T", "oggi", "2025: 30,2", "red", (1500, 330), 72)])
S("5", "E con la Spagna, alla stessa età, c'è il nostro Paese: l'Italia, con 30,2 anni.",
  map=(12.5, 42.4, 5.7), start=(-2, 41, 5.0), fills=[F("spain", "tan", 0, 0.35), F("italy", "blue", "Italia", 0.7)],
  labels=[("T", "30,2", "ITALIA: 30,2 ANNI", "blue", (1500, 220), 86)], pins=["roma"], sfx=[["boom", "30,2", -8]])
S("5", "Quindi, numeri alla mano, un giovane italiano lascia la casa dei genitori quasi quattro anni dopo la media dell'Unione europea, che è di 26,3 anni.",
  map=(12.0, 45.0, 4.8), start=(12.5, 42.4, 5.7), fills=[F("italy", "blue", 0, 0.65)],
  labels=[("T", "quattro anni", "+3,9 ANNI", "blue", (1500, 220), 96), ("T", "26,3", "MEDIA UE: 26,3", "orange", (1500, 340), 66)])
S("5", "E i nostri vicini escono molto prima: in Francia a 23,8 anni, in Germania a 24,1, in Austria a 25,2.",
  map=(8.5, 47.0, 5.0), start=(12.0, 45.0, 4.8), fills=[F("italy", "blue", 0, 0.65), F("france", "red", "Francia", 0.45), F("germany", "red", "Germania", 0.45), F("austria", "red", "Austria", 0.5)],
  labels=[("L", "Francia", "23,8", (2.4, 46.8), -40, 46, True), ("L", "Germania", "24,1", (10.4, 51.0), -40, 46, True), ("L", "Austria", "25,2", (14.5, 47.5), -40, 46, True)])
S("5", "Anche da noi c'è differenza tra uomini e donne: i ragazzi escono a 30,9 anni, le ragazze a 29,3.",
  foto=["roma"], labels=[("T", "30,9", "UOMINI 30,9", "blue", (1500, 220), 70), ("T", "29,3", "DONNE 29,3", "orange", (1500, 330), 70)])
S("5", "In Italia, poi, questa età non si muove da più di dieci anni.",
  map=(12.5, 42.4, 5.5), start=(12.5, 42.4, 5.9), fills=[F("italy", "blue", 0, 0.6)], icons=[("⏸️", "muove", (13.2, 41.8), 100)])
S("5", "Nel 2014 era di 30,1 anni. Undici anni dopo, 30,2: un solo decimo in più.",
  vintage=(12.5, 42.4, 5.8, ["v_italy", "v_france", "v_switzerland", "v_austria", "v_slovenia", "v_croatia"]), year="2014",
  labels=[("Lv", "2014", "ITALIA", (12.5, 42.8), 0, 60), ("T", "30,1", "2014: 30,1", "orange", (1500, 350), 76)])
S("5", "Secondo Eurostat, nel 2025 viveva ancora con i genitori il 50,7 per cento degli italiani tra i venticinque e i trentaquattro anni: più di uno su due.",
  map=(12.5, 42.4, 5.6), start=(12.5, 42.4, 5.9), fills=[F("italy", "blue", 0, 0.65)],
  labels=[("T", "50,7", "25-34 ANNI: 50,7%", "blue", (1500, 220), 80)], icons=[("🏠", "genitori", (12.0, 43.5), 100)], sfx=[["boom", "50,7", -8]])
S("5", "Nel 2014 erano il 48,4 per cento: in undici anni la quota è cresciuta ancora. Nella media dell'Unione, invece, oggi sono il 30,1 per cento.",
  map=(12.0, 46.0, 4.6), start=(12.5, 42.4, 5.4), fills=[F("italy", "blue", 0, 0.65)], labels=[("T", "48,4", "ITALIA 2014: 48,4%", "blue", (1500, 220), 66), ("T", "30,1", "MEDIA UE: 30,1%", "orange", (1500, 330), 66)])
S("5", "E se allarghiamo lo sguardo dai diciotto ai trentaquattro anni, la quota sale al 69,1 per cento: quasi sette giovani su dieci.",
  foto=["bologna"], labels=[("T", "69,1", "18-34 ANNI: 69,1%", "blue", (1500, 220), 76)])
S("5", "Una volta questo tema fece molto discutere. Quando era ministro dell'Economia, tra il 2006 e il 2008, Tommaso Padoa-Schioppa usò una parola rimasta famosa: bamboccioni.",
  vintage=(12.4964, 41.9028, 7.0, ["v_italy"]), year="2006-2008",
  labels=[("T", "bamboccioni", "«BAMBOCCIONI»", "orange", (1500, 350), 86)])
S("5", "Da allora sono passati quasi vent'anni. E dal 2014 a oggi, in Italia, l'età di uscita da casa non è mai scesa sotto i 29,9 anni.",
  foto=["milano"])

# 4 MACEDONIA DEL NORD
S("4", "Torniamo nei Balcani per il quarto posto: la Macedonia del Nord, con 30,7 anni.",
  map=(21.7, 41.6, 7.4), start=(12.5, 42.4, 5.0), chapter=("Posizione 4", "Macedonia del Nord"),
  fills=[F("italy", "blue", 0, 0.5), F("spain", "tan", 0, 0.3), F("macedonia", "red", 1.8)],
  labels=[("T", "30,7", "30,7 ANNI", "red", (1500, 350), 96)], pins=["skopje"], sfx=[["coin", "30,7", -8]])
S("4", "Ma se guardiamo solo i ragazzi, qui c'è il record d'Europa: gli uomini lasciano casa in media a 33,6 anni.",
  map=(21.7, 41.6, 7.8), fills=[F("macedonia", "red")],
  labels=[("T", "33,6", "UOMINI 33,6: RECORD", "blue", (1500, 220), 72)], icons=[("🏆", "record", (21.0, 42.0), 90)], sfx=[["boom", "record", -8]])
S("4", "Le ragazze, invece, a 27,6. Sei anni di differenza: la più grande di tutta la classifica.",
  foto=["skopje"], labels=[("T", "27,6", "DONNE 27,6", "orange", (1500, 220), 72), ("T", "Sei anni", "6 ANNI DI DIFFERENZA", "red", (1500, 330), 62)])
S("4", "Eppure anche qui l'età sta scendendo: nel 2020 era di 32,1 anni.",
  vintage=(21.7, 41.6, 7.2, ["v_macedonia", "v_serbia", "v_greece", "v_albania", "v_bulgaria"]), year="2020",
  labels=[("Lv", "anche qui", "MACEDONIA", (21.7, 41.75), 0, 56), ("T", "32,1", "2020: 32,1 ANNI", "orange", (1500, 350), 70)])
S("4", "E Skopje, la capitale, sorge sul fiume Vardar, attraversato dal vecchio ponte di pietra.",
  map=(21.4317, 41.9961, 12.6), start=(21.6, 41.8, 8.0), street=True,
  labels=[("L", "Skopje", "SKOPJE", "skopje", -70, 46)], pins=["skopje"])
S("4", "Secondo Eurostat, nel 2024 in Macedonia del Nord viveva con i genitori il 71,5 per cento dei giovani tra i diciotto e i trentaquattro anni.",
  foto=["skopje2"], labels=[("T", "71,5", "18-34 ANNI: 71,5%", "red", (1500, 220), 76)])

# 2 GRECIA E SLOVACCHIA
S("2", "E arriviamo al podio. Secondo posto, ancora a pari merito. Il primo è la Grecia, con 30,9 anni.",
  map=(22.5, 39.0, 6.2), start=(21.5, 41.8, 6.0), chapter=("Posizione 2", "Grecia e Slovacchia"),
  fills=[F("italy", "blue", 0, 0.5), F("macedonia", "tan", 0, 0.3), F("greece", "red", "Grecia")],
  labels=[("T", "30,9", "30,9 ANNI", "red", (1500, 350), 96)], pins=["atene"], sfx=[["boom", "30,9", -8]])
S("2", "In Grecia i ragazzi escono di casa a 32,2 anni, le ragazze a 29,4.",
  map=(22.8, 39.0, 6.5), fills=[F("greece", "red")],
  labels=[("T", "32,2", "UOMINI 32,2", "blue", (1500, 220), 70), ("T", "29,4", "DONNE 29,4", "orange", (1500, 330), 70)])
S("2", "E in Grecia l'età è salita: nel 2014 era di 29,3 anni.",
  vintage=(22.5, 39.0, 6.1, ["v_greece", "v_turkey", "v_albania", "v_macedonia", "v_bulgaria"]), year="2014",
  labels=[("Lv", "Grecia", "GRECIA", (22.0, 39.4), 0, 60), ("T", "29,3", "2014: 29,3 ANNI", "orange", (1500, 350), 70)])
S("2", "Oggi oltre metà dei greci tra i venticinque e i trentaquattro anni vive con i genitori: il 56,3 per cento.",
  foto=["atene"], labels=[("T", "56,3", "25-34 ANNI: 56,3%", "red", (1500, 220), 76)])
S("2", "E tra i diciotto e i trentaquattro anni la quota arriva al sessantotto per cento.",
  map=(23.728, 37.984, 11.2), start=(22.8, 38.6, 7.0), labels=[("L", "anni", "ATENE", "atene", -60, 46), ("T", "sessantotto", "18-34 ANNI: 68%", "red", (1500, 220), 76)], pins=["atene"])
S("2", "Poco più in alto sulla cartina, a pari merito, c'è la Slovacchia: anche qui 30,9 anni.",
  map=(19.5, 48.7, 6.9), start=(22, 41, 5.4), fills=[F("italy", "blue", 0, 0.5), F("greece", "tan", 0, 0.35), F("slovakia", "red", "Slovacchia")],
  labels=[("T", "30,9", "30,9 ANNI", "red", (1500, 220), 96)], pins=["bratislava"], sfx=[["coin", "30,9", -8]])
S("2", "Anche in Slovacchia i ragazzi escono a 32,2 anni, e le ragazze a 29,5, quasi come in Grecia.",
  map=(19.6, 48.7, 7.2), fills=[F("slovakia", "red")],
  labels=[("T", "32,2", "UOMINI 32,2", "blue", (1500, 220), 70), ("T", "29,5", "DONNE 29,5", "orange", (1500, 330), 70)])
S("2", "E qui vive con i genitori il 54,3 per cento dei giovani tra i venticinque e i trentaquattro anni: anche in Slovacchia, più di uno su due.",
  map=(19.4, 48.7, 7.0), start=(19.6, 48.7, 7.3), fills=[F("slovakia", "red", 0, 0.5)], labels=[("T", "54,3", "25-34 ANNI: 54,3%", "red", (1500, 220), 76)], icons=[("🏠", "genitori", (19.0, 49.0), 90)])
S("2", "La Slovacchia è il Paese più costante di tutta la classifica: dal 2014 a oggi l'età media è sempre rimasta tra i 30,8 e i trentuno anni.",
  foto=["bratislava"], labels=[("T", "30,8", "DAL 2014: 30,8 - 31,0", "orange", (1460, 220), 64)])
S("2", "E Bratislava, la capitale, è a circa cinquantacinque chilometri da Vienna, in linea d'aria: due capitali vicinissime.",
  map=(16.75, 48.2, 8.8), start=(17.1, 48.14, 10.5), fills=[F("slovakia", "red", 0, 0.45), F("austria", "tan", 0, 0.4)],
  labels=[("L", "Bratislava", "BRATISLAVA", "bratislava", -60, 44), ("L", "Vienna", "VIENNA", "vienna", -60, 44), ("T", "cinquantacinque", "≈ 55 KM", "red", (1500, 220), 90)],
  pins=["vienna"], routes=[("bv", "Bratislava", [list((16.3725, 48.208333)), list((17.109722, 48.143889))])])

# 1 CROAZIA
S("1", "Primo posto: la Croazia. Qui si lascia la casa dei genitori in media a 31,5 anni.",
  map=(16.2, 44.9, 6.8), start=(17.5, 48.0, 6.0), chapter=("Posizione 1", "Croazia"),
  fills=[F("italy", "blue", 0, 0.5), F("greece", "tan", 0, 0.3), F("slovakia", "tan", 0, 0.3), F("croatia", "red", 1.8)],
  labels=[("T", "31,5", "31,5 ANNI", "red", (1500, 350), 110)], pins=["zagabria"], sfx=[["boom", "31,5", -6]])
S("1", "I ragazzi croati escono di casa a 32,8 anni. E anche le ragazze arrivano a trenta: sono le più tarde d'Europa.",
  map=(16.3, 44.8, 7.1), fills=[F("croatia", "red")],
  labels=[("T", "32,8", "UOMINI 32,8", "blue", (1500, 220), 70), ("T", "trenta", "DONNE 30,0", "orange", (1500, 330), 70)], icons=[("🏆", "tarde", (17.5, 45.6), 90)])
S("1", "E la quota di giovani che vivono con i genitori è la più alta tra i Paesi della classifica: il 62,3 per cento, tra i venticinque e i trentaquattro anni.",
  foto=["zagabria"], labels=[("T", "62,3", "25-34 ANNI: 62,3%", "red", (1500, 220), 80)], sfx=[["coin", "62,3", -6]])
S("1", "Se allarghiamo ai giovani tra i diciotto e i trentaquattro anni, sono il 75,3 per cento: tre su quattro.",
  map=(15.98, 45.81, 10.8), start=(16.2, 45.3, 7.4), labels=[("L", "giovani", "ZAGABRIA", "zagabria", -60, 46), ("T", "75,3", "18-34 ANNI: 75,3%", "red", (1500, 220), 76)], pins=["zagabria"], sfx=[["boom", "tre su quattro", -8]])
S("1", "Nel 2022 l'età media in Croazia era ancora più alta: 33,4 anni.",
  vintage=(16.2, 44.9, 6.6, ["v_croatia", "v_slovenia", "v_bosnia", "v_hungary", "v_serbia", "v_italy"]), year="2022",
  labels=[("Lv", "Croazia", "CROAZIA", (15.6, 45.4), 0, 60), ("T", "33,4", "2022: 33,4 ANNI", "orange", (1500, 350), 72)])
S("1", "E Zagabria, la capitale, è a circa centosettanta chilometri da Trieste.",
  map=(14.9, 45.75, 8.0), start=(15.98, 45.81, 10.0), fills=[F("italy", "blue", 0, 0.5), F("slovenia", "tan", 0, 0.3), F("croatia", "red", 0, 0.45)],
  labels=[("L", "Zagabria", "ZAGABRIA", "zagabria", -60, 44), ("L", "Trieste", "TRIESTE", "trieste", -60, 44), ("T", "centosettanta", "≈ 170 KM", "red", (1500, 220), 90)],
  pins=["trieste"], routes=[("zt", "Zagabria", [list((13.770278, 45.650278)), list((15.9775, 45.813056))])])
S("1", "Ed è un Paese che gli italiani conoscono bene, dall'Istria alla Dalmazia.",
  foto=["spalato"])

# L'ALTRO CAPO D'EUROPA
S("NORD", "E dall'altra parte della classifica? Il Paese dove si esce di casa prima è la Finlandia, con 21,3 anni.",
  map=(25.5, 63.5, 4.9), start=(16, 45, 4.6), chapter=("All'altro capo", "Finlandia e Danimarca"),
  fills=[F("italy", "blue", 0, 0.5), F("finland", "green", 1.8, 0.55)],
  labels=[("T", "21,3", "21,3 ANNI", "green", (1500, 350), 96)], pins=["helsinki"], sfx=[["ding", "21,3", -8]])
S("NORD", "Seguono la Danimarca, con 21,8, e la Svezia, con 23,1.",
  map=(17, 60, 4.5), start=(25.5, 63.5, 4.9), fills=[F("finland", "green", 0, 0.5), F("denmark", "green", "Danimarca", 0.55), F("sweden", "green", "Svezia", 0.55)],
  labels=[("L", "Danimarca", "21,8", (9.3, 56.1), -40, 46, True), ("L", "Svezia", "23,1", (15.5, 62.0), -40, 46, True)])
S("NORD", "In Finlandia vive con i genitori solo il quattro per cento dei giovani tra i venticinque e i trentaquattro anni.",
  foto=["helsinki"], labels=[("T", "quattro", "25-34 ANNI: 4%", "green", (1500, 220), 80)])
S("NORD", "In Danimarca il 3,9 per cento. In Italia, ricordiamolo, più del 50.",
  map=(11, 50, 4.4), start=(12, 55.5, 6.0), fills=[F("denmark", "green", 0, 0.6), F("italy", "blue", 0, 0.65)],
  labels=[("T", "3,9", "DANIMARCA 3,9%", "green", (1500, 220), 70), ("T", "50", "ITALIA 50,7%", "blue", (1500, 330), 70)], sfx=[["boom", "50", -8]])
S("NORD", "Malta, a sud della Sicilia, nel 2017 era a trentuno anni. Oggi è a 27,5, fuori dai primi dieci.",
  map=(14.4, 36.5, 7.7), start=(14.0, 37.5, 6.8), fills=[F("italy", "blue", 0, 0.5), F("malta", "red", "Malta", 0.7)],
  labels=[("T", "trentuno", "2017: 31,0", "orange", (1500, 220), 72), ("T", "27,5", "2025: 27,5", "red", (1500, 330), 72)])
S("NORD", "E la Lituania è scesa da 26,1 anni nel 2014 a 22,7 oggi: il calo più forte d'Europa.",
  map=(23.9, 55.3, 6.2), start=(14.4, 40, 4.4), fills=[F("lithuania", "green", "Lituania", 0.55)],
  labels=[("T", "26,1", "2014: 26,1", "orange", (1500, 220), 72), ("T", "22,7", "2025: 22,7", "green", (1500, 330), 72)], icons=[("📉", "calo", (24.5, 55.0), 90)])
S("NORD", "Insomma, da Nord a Sud, l'Europa si divide quasi in due: chi esce di casa poco dopo i vent'anni, e chi intorno ai trenta.",
  map=(14, 50, 4.0), start=(11, 50, 4.4),
  fills=[F("italy", "blue", 0, 0.6)] + [F(g, "red", 0.3, 0.45) for g in ["croatia", "greece", "slovakia", "macedonia", "spain", "serbia", "bosnia", "portugal", "slovenia"]]
  + [F(g, "green", 1.2, 0.45) for g in ["finland", "denmark", "sweden"]])

# CHIUSURA
S("CHIUSURA", "E tu, a che età sei uscito di casa? E i tuoi figli o i tuoi nipoti? Raccontacelo nei commenti.",
  foto=["chiusura1", "chiusura2", "chiusura3", "chiusura4"])
S("CHIUSURA", "Se ti piace scoprire l'Italia e il mondo mappa per mappa, iscriviti al canale. Ci vediamo alla prossima classifica.",
  map=(12.4, 42.2, 5.6), fills=[F("italy", "blue", 0, 0.5)], fine=True)

GEOMS = {"italy": {"country": "Italy"}, "slovenia": {"country": "Slovenia"}, "portugal": {"country": "Portugal"},
         "bosnia": {"country": "Bosnia and Herzegovina"}, "serbia": {"country": "Republic of Serbia"}, "spain": {"country": "Spain"},
         "macedonia": {"country": "North Macedonia"}, "greece": {"country": "Greece"}, "slovakia": {"country": "Slovakia"},
         "croatia": {"country": "Croatia"}, "finland": {"country": "Finland"}, "denmark": {"country": "Denmark"}, "sweden": {"country": "Sweden"},
         "uk": {"country": "United Kingdom"}, "montenegro": {"country": "Montenegro"}, "austria": {"country": "Austria"},
         "france": {"country": "France", "bbox": [-6, 41, 10, 52]}, "switzerland": {"country": "Switzerland"}, "hungary": {"country": "Hungary"},
         "romania": {"country": "Romania"}, "albania": {"country": "Albania"}, "bulgaria": {"country": "Bulgaria"}, "turkey": {"country": "Turkey"}, "germany": {"country": "Germany"}, "malta": {"country": "Malta"}, "lithuania": {"country": "Lithuania"}}
TOP10 = ["lubiana", "lisbona", "sarajevo", "belgrado", "madrid", "roma", "skopje", "atene", "bratislava", "zagabria"]



V_INK = [60, 40, 25]


def at_of(frase, x, default):
    if isinstance(x, (int, float)):
        return x
    if isinstance(x, tuple) and x[0] == "Q":
        return quando(frase, x[1])
    if isinstance(x, str):
        return quando(frase, x)
    return default


def ll(p):
    return list(P[p]) if isinstance(p, str) else list(p)


def main():
    S_ = []
    cam = (15, 25, 2.6)
    k_foto = 0
    for i, (sez, frase, v) in enumerate(C):
        n = i + 1
        AUDIO["dur"] = dur_audio(n)
        d = dur(tts(frase))
        sc = {"text": frase, "tts": tts(frase).replace("ISTAT", "Istat").replace("Agenzia ICE", "Agenzia Ice").replace("l'ICE", "l'Ice")
              }
        labels, icons, rings, sfx = [], [], [], []
        if "foto" in v:
            ks = v["foto"]
            if len(ks) == 1:
                sc.update({"style": "photo", **foto(ks[0], ["in", "out"][k_foto % 2])})
            else:
                sc.update({"style": "photo", "photos": [foto(k, ["in", "out"][j % 2]) for j, k in enumerate(ks)]})
            k_foto += 1
        elif "vintage" in v:
            lon, lat, z, lands = v["vintage"]
            sc.update({"style": "vintage", "vintage_land": lands,
                       "year": {"at": 0.1, "text": v["year"], "y": 170, "size": 130},
                       "camera": [[0, lon - 0.02 * 2 ** (8 - z), lat, z - 0.4, 0.6], [0.6, lon, lat, z, max(1.5, d - 0.6)]]})
            cam = (lon, lat, z)
        else:
            tgt = tuple(v["map"])
            sc["style"] = "street" if v.get("street") else "satellite"
            if sc["style"] == "street" and cam[2] < tgt[2] - 4:
                pass
            if "start" in v:
                st = v["start"]
                cam_k = [[0, *st, 0.1], [0.1, *tgt, min(2.4, d * 0.5)]]
            elif v.get("chapter"):
                mid = ((cam[0] + tgt[0]) / 2, (cam[1] + tgt[1]) / 2, max(2.2, min(cam[2], tgt[2]) - 2.0))
                cam_k = [[0, *cam], [0.1, *mid, 1.0], [1.2, *tgt, 1.4]]
            else:
                cam_k = [[0, *cam], [0.1, *tgt, min(1.8, d * 0.4)]]
            end = cam_k[-1][0] + cam_k[-1][4]
            drift = (tgt[0], tgt[1], tgt[2] + (0.35 if tgt[2] < 12 else 0.25))
            if d - end > 1.0:
                cam_k.append([end, *drift, d - end + 0.6])
            sc["camera"] = cam_k
            cam = drift
            fl = []
            # primi piani di città (zoom >= 9.5): niente velo colorato sul Paese (nelle anteprime del 6/12 copriva tutto di rosso scuro)
            for f in [f for f in v.get("fills", []) if not (tgt[2] >= 9.5 and f.get("alpha", 0.5) <= 0.3)]:
                f = dict(f); f["at"] = at_of(frase, f["at"], 0)
                fl.append(f)
            if fl:
                sc["fills"] = fl
        if v.get("chapter"):
            sc["chapter"], sc["chapter_sub"] = v["chapter"]
        base_t = 2.6 if v.get("chapter") else 0.6
        for lab in v.get("labels", []):
            if lab[0] == "T":
                _, w, txt, bg, xy, size = lab
                a = quando(frase, w)
                if v.get("chapter"):
                    a = max(a, 2.6)
                labels.append(T(a, txt, bg, xy, size))
            elif lab[0] in ("L", "Lv"):
                w, txt, p, dy, size = lab[1:6]
                a = quando(frase, w)
                if v.get("chapter"):
                    a = max(a, base_t)
                ex = {}
                if lab[0] == "Lv":
                    ex = {"serif": True, "shadow": False, "color": V_INK}
                elif len(lab) > 6 and lab[6]:
                    ex = {"tag": True, "bg": "red"}
                labels.append(L(a, txt, ll(p), dy, size, **ex))
        for j, p in enumerate(v.get("pins", [])):
            a = base_t - 0.4 + 0.5 * j if v.get("chapter") else 0.5 + 0.4 * j
            icons.append(pin(a, ll(p))); rings.append(ring(a + 0.2, ll(p)))
        if v.get("pins_all"):
            for j, p in enumerate(TOP10):
                icons.append(pin(round(0.8 + 0.22 * j, 2), ll(p), 54))
        for em, w, p, size in v.get("icons", []):
            icons.append({"at": quando(frase, w) if w in frase else 0.8, "emoji": em, "lonlat": ll(p), "size": size})
        for kind, w, db in v.get("sfx", []):
            sfx.append([quando(frase, w) if isinstance(w, str) else w, kind, db])
        for rid, w, pts in v.get("routes", []):
            sc.setdefault("routes", []).append({"id": rid, "at": quando(frase, w), "dur": 2.0, "pts": pts})
        if v.get("fine"):
            labels = [{"at": 0.3, "text": "IL BEL PAESE", "xy": [960, 170], "size": 92},
                      {"at": 0.8, "text": "L'Italia e il mondo, mappa per mappa", "xy": [960, 270], "size": 46, "serif": True}]
        if labels:
            sc["labels"] = labels
        if icons:
            sc["icons"] = icons
        if rings:
            sc["rings"] = rings
        if sfx:
            sc["sfx"] = sfx
        S_.append(sc)
    for sc in S_:
        for l in sc.get("labels", []):
            if "xy" in l and l.get("tag"):
                mezza = len(l["text"]) * l["size"] * 0.33 + 30
                l["xy"][0] = int(max(40 + mezza, min(l["xy"][0], 1920 - 40 - mezza)))
    usati = {g for sc in S_ for f in sc.get("fills", []) for g in [f["geom"]]} | {g for sc in S_ for g in sc.get("vintage_land", [])}
    geoms = {}
    for g in usati:
        geoms[g] = GEOMS[g[2:] if g.startswith("v_") else g]
    sb = {"format": "16:9", "crf": 21, "maxrate": "4500k", "gap": 0.05, "tail": 1.2, "crossfade": 0.4,
          "fonti": "Eurostat yth_demo_030 (aprile 2026), ilc_lvps08 (ottobre 2026); Wikipedia", "geoms": geoms, "scenes": S_}
    json.dump(sb, open(os.path.join(QUI, "storyboard.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    # copione.md
    out, prev = ["# A che età si lascia casa in Europa — copione\n"], None
    for sez, frase, v in C:
        if sez != prev:
            out.append(f"\n## {'POSIZIONE ' + sez if sez.isdigit() else sez}" + (f" — {v['chapter'][1]}" if v.get("chapter") else "") + "\n")
            prev = sez
        out.append(frase)
    open(os.path.join(QUI, "copione.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
    parole = sum(len(s["tts"].split()) for s in S_)
    print(len(S_), "scene;", sum(1 for s in S_ if s["style"] == "photo"), "foto;", sum(len(s["text"].split()) for s in S_), "parole testo;",
          parole, "parole voce;", f"{sum(dur(s['tts']) + 0.05 for s in S_) / 60:.1f} min stimati")
    if "--elenco" in sys.argv:
        for i, s in enumerate(S_, 1):
            print(i, s["style"][:3], s.get("chapter_sub", ""), "|", s["text"][:90], "|", [l["text"] for l in s.get("labels", [])])


if __name__ == "__main__":
    main()
