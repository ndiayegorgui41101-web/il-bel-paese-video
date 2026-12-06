#!/usr/bin/env python3
"""Gli stipendi più alti d'Europa (Eurostat, 2025) -> storyboard.json + copione.md
Una scena = 1-2 frasi. Ogni scena è scritta qui (contenuto) con il suo visivo (mappa, stradale, antica, foto).
Stipendi: Eurostat nama_10_fte (average full-time adjusted salary per employee, EUR), aggiornata il 6/11/2026.
Salari minimi: Eurostat earn_mw_cur (luglio 2026). Prezzi: Eurostat prc_ppp_ind (PLI consumi delle famiglie, 2024).
Abitanti: Eurostat demo_pjan 1/1/2025. Italiani in Germania: Fondazione Migrantes RIM 2026. Marcinelle e Finlandia: Wikipedia it.
Coordinate: Wikipedia it (wiki/coords.json, 6/12/2026); Stoccolma e Copenaghen da en.wikipedia; Madrid da Wikidata.
Colori: Italia sempre blu; il Paese della posizione in rosso, quelli già svelati in beige.
Uso: python3 genera_storyboard.py [--elenco]"""
import json, os, re, sys, subprocess
QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, "..", "..", "sistema"))
from numeri_it import tts

# coordinate (lon, lat) da Wikipedia it (wiki/coords.json, 4/12/2026); Madrid e Amsterdam da Wikidata (la voce it arrotonda)
P = {"lubiana": (14.5083, 46.0555), "trieste": (13.770278, 45.650278), "parigi": (2.351944, 48.856667), "stoccolma": (18.068611, 59.329444),
     "helsinki": (24.9375, 60.170833), "berlino": (13.383333, 52.516667), "vienna": (16.3725, 48.208333), "brennero": (11.5075, 47.0033),
     "bruxelles": (4.352425, 50.846686), "marcinelle": (4.443889, 50.3975), "dublino": (-6.260278, 53.349722), "copenaghen": (12.568333, 55.676111),
     "lussemburgo": (6.13, 49.611389), "roma": (12.482778, 41.893056), "madrid": (-3.703333, 40.416944), "valletta": (14.507789, 35.894892),
     "vilnius": (25.28, 54.687222), "milano": (9.19, 45.466944)}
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
# visivo: dict con "map": (lon, lat, zoom) o "street": (...) o "foto": [chiavi] o "vintage": (...) + elementi
C = []


def S(sez, frase, **v):
    C.append((sez, frase, v))


# INTRO — ESPERIMENTO 06/12: leva del titolo "domanda sull'Italia" (il resto come la scelta di base)
S("INTRO", "Fino al 2022 l'Italia era tra i dieci Paesi dell'Unione europea con gli stipendi più alti. Oggi non lo è più.",
  map=(12, 50, 4.0), start=(20, 30, 2.4), fills=[F("italy", "blue", 0.8, 0.6)],
  labels=[("T", "dieci", "TOP 10", "blue", (1560, 220), 110), ("T", "Oggi", "OGGI?", "red", (1560, 350), 96)],
  sfx=[["riser", 0.05, -8], ["boom", "Oggi", -8]], icons=[("💶", "stipendi", (12.5, 42.6), 90)])
S("INTRO", "Nel frattempo tre Paesi ci hanno superato. E uno di questi, nel 2000, pagava stipendi pari a meno di due terzi dei nostri.",
  foto=["intro1", "intro2", "intro3", "intro4"])
S("INTRO", "Oggi vediamo i dieci Paesi d'Europa dove si guadagna di più, dal decimo al primo, con i dati Eurostat pubblicati a novembre 2026.",
  map=(12, 50, 4.1), fills=[F("italy", "blue", 0, 0.6)], pins_all=True,
  labels=[("T", "dieci Paesi", "TOP 10 STIPENDI", "blue", (1500, 220), 90)], sfx=[["boom", "dieci Paesi", -8]])
S("INTRO", "Parliamo dello stipendio medio lordo di un anno, per un lavoratore a tempo pieno, nel 2025. In classifica ci sono i Paesi dell'Unione che comunicano questo dato: mancano solo i Paesi Bassi.",
  map=(8, 50, 4.6), fills=[F("italy", "blue", 0, 0.6), F("netherlands", "tan", "Paesi Bassi", 0.6)],
  labels=[("T", "lordo", "STIPENDIO LORDO 2025", "blue", (1460, 220), 66), ("L", "Paesi Bassi", "PAESI BASSI: N.D.", (5.3, 52.2), -50, 40, True)])
S("INTRO", "E alla fine vediamo dove si trova il nostro Paese, e chi ci ha superato.",
  map=(12.5, 42.6, 5.6), start=(12, 48, 4.4), fills=[F("italy", "blue", 0, 0.6)], icons=[("❓", "nostro Paese", (12.5, 42.6), 110)])

# 10 SLOVENIA
S("10", "Decimo posto, e siamo appena oltre il confine di Trieste: la Slovenia, con 37.586 euro lordi all'anno.",
  map=(14.8, 46.1, 7.6), start=(12, 48, 4.6), chapter=("Posizione 10", "Slovenia"),
  fills=[F("italy", "blue", 0, 0.5), F("slovenia", "red", 1.8)],
  labels=[("T", "37.586", "37.586 € L'ANNO", "red", (1500, 350), 86)], pins=["lubiana"], sfx=[["coin", "37.586", -8]])
S("10", "Se dividiamo per dodici mesi, fanno più di tremila euro lordi al mese.",
  map=(14.9, 46.1, 7.9), fills=[F("slovenia", "red")], labels=[("T", "tremila", "≈ 3.130 € AL MESE", "red", (1500, 220), 80)],
  icons=[("💶", "mese", (14.6, 46.3), 90)])
S("10", "Ed è un Paese piccolo: secondo Eurostat, all'inizio del 2025 la Slovenia aveva poco più di due milioni di abitanti.",
  map=(14.9, 46.1, 8.2), start=(14.9, 46.1, 7.9), fills=[F("slovenia", "red", 0, 0.45)], labels=[("T", "due milioni", "≈ 2,1 MILIONI DI ABITANTI", "red", (1460, 220), 56)],
  icons=[("👥", "abitanti", (15.3, 46.4), 80)])
S("10", "Una volta la Slovenia era molto indietro: nel 2000 lo stipendio medio era di 12.936 euro.",
  vintage=(14.2, 45.9, 7.0, ["v_slovenia", "v_italy", "v_austria", "v_croatia"]), year="2000",
  labels=[("Lv", "Slovenia", "SLOVENIA", (14.8, 46.15), 0, 60), ("T", "12.936", "2000: 12.936 €", "orange", (1500, 350), 70)])
S("10", "Meno di due terzi di quello italiano, che allora era di 21.056 euro.",
  vintage=(13.3, 45.0, 6.4, ["v_slovenia", "v_italy", "v_austria", "v_croatia"]), year="2000",
  labels=[("Lv", "italiano", "ITALIA", (12.3, 44.3), 0, 60), ("T", "21.056", "ITALIA 2000: 21.056 €", "blue", (1460, 350), 64)])
S("10", "Da allora la corsa non si è più fermata. Negli ultimi dieci anni lo stipendio sloveno è cresciuto del 70 per cento: nessun altro Paese dei primi dieci ha corso così tanto.",
  foto=["lubiana"], labels=[("T", "70 per cento", "+70% IN 10 ANNI", "red", (1460, 220), 76)], sfx=[["boom", "70 per cento", -8]])
S("10", "In Slovenia c'è anche un salario minimo fissato per legge: secondo Eurostat, a luglio 2026 era di 1.482 euro al mese.",
  map=(14.5083, 46.0555, 11.0), start=(14.6, 46.1, 8.0), fills=[F("slovenia", "red", 0, 0.25)],
  labels=[("L", "Slovenia", "LUBIANA", "lubiana", -60, 46), ("T", "1.482", "SALARIO MINIMO 1.482 €", "red", (1460, 220), 60)], pins=["lubiana"])
S("10", "E Lubiana, la capitale, è a circa settantacinque chilometri da Trieste, in linea d'aria.",
  map=(14.15, 45.85, 8.6), start=(14.5, 46.05, 10.0), fills=[F("italy", "blue", 0, 0.5), F("slovenia", "red", 0, 0.4)],
  labels=[("L", "Trieste", "TRIESTE", "trieste", -60, 44), ("T", "settantacinque", "≈ 75 KM", "blue", (1500, 220), 90)],
  pins=["trieste"], routes=[("ts", "linea", [list((13.770278, 45.650278)), list((14.5083, 46.0555))])])

# 9 FRANCIA
S("9", "Spostandoci a ovest, nono posto: la Francia, con 44.734 euro lordi all'anno.",
  map=(2.5, 46.6, 5.6), start=(10, 46, 4.6), chapter=("Posizione 9", "Francia"),
  fills=[F("italy", "blue", 0, 0.5), F("slovenia", "tan", 0, 0.35), F("france", "red", 1.8)],
  labels=[("T", "44.734", "44.734 € L'ANNO", "red", (1500, 350), 86)], pins=["parigi"], sfx=[["coin", "44.734", -8]])
S("9", "Circa 3.700 euro lordi al mese. Ed è sopra la media dell'Unione, che nel 2025 era di 41.464 euro.",
  map=(2.3, 46.8, 5.9), fills=[F("france", "red")],
  labels=[("T", "3.700", "≈ 3.730 € AL MESE", "red", (1500, 220), 76), ("T", "41.464", "MEDIA UE: 41.464 €", "orange", (1500, 330), 64)])
S("9", "Ma nel 2025 lo stipendio francese è cresciuto solo dell'1,8 per cento: il passo più lento tra i primi dieci.",
  foto=["parigi"], labels=[("T", "1,8", "+1,8% NEL 2025", "red", (1500, 220), 80)])
S("9", "La Francia ha un salario minimo, lo Smic: a luglio 2026 valeva 1.867 euro al mese.",
  map=(2.3522, 48.8567, 10.6), start=(2.4, 47.5, 6.6), fills=[F("france", "red", 0, 0.25)],
  labels=[("L", "Francia", "PARIGI", "parigi", -60, 46), ("T", "1.867", "SALARIO MINIMO 1.867 €", "red", (1460, 220), 60)], pins=["parigi"])
S("9", "E rispetto all'Italia la distanza è cresciuta. Nel 2000 un lavoratore francese guadagnava quasi quattromila euro all'anno più di uno italiano.",
  vintage=(6.5, 45.5, 5.2, ["v_france", "v_italy", "v_switzerland", "v_spain"]), year="2000",
  labels=[("Lv", "francese", "FRANCIA", (2.4, 46.8), 0, 56), ("Lv", "italiano", "ITALIA", (12.3, 43.6), 0, 56),
          ("T", "quattromila", "+3.948 €", "orange", (1500, 350), 76)])
S("9", "Oggi la differenza è più del doppio: oltre diecimilacinquecento euro.",
  map=(6.5, 45.5, 5.3), start=(6.5, 45.5, 5.0), fills=[F("italy", "blue", 0, 0.55), F("france", "red", 0, 0.5)],
  labels=[("T", "diecimilacinquecento", "OGGI: +10.521 €", "red", (1500, 220), 80)], sfx=[["boom", "diecimilacinquecento", -8]])

# 8 SVEZIA
S("8", "Saliamo verso il Nord Europa. Ottavo posto: la Svezia, con 49.622 euro lordi all'anno.",
  map=(16.0, 61.5, 4.9), start=(6, 50, 4.2), chapter=("Posizione 8", "Svezia"),
  fills=[F("italy", "blue", 0, 0.5), F("france", "tan", 0, 0.3), F("slovenia", "tan", 0, 0.3), F("sweden", "red", 1.8)],
  labels=[("T", "49.622", "49.622 € L'ANNO", "red", (1500, 350), 86)], pins=["stoccolma"], sfx=[["coin", "49.622", -8]])
S("8", "Fanno più di quattromila euro lordi al mese. E nel 2025 sono saliti del 7 per cento, come in Slovenia.",
  map=(16.5, 61.0, 5.2), fills=[F("sweden", "red")],
  labels=[("T", "quattromila", "≈ 4.135 € AL MESE", "red", (1500, 220), 76), ("T", "7 per cento", "+7% NEL 2025", "red", (1500, 330), 76)],
  icons=[("📈", "saliti", (15.0, 62.5), 90)])
S("8", "La Svezia ha circa dieci milioni e seicentomila abitanti: è la più popolosa dei Paesi nordici.",
  map=(16.8, 60.5, 5.0), start=(16.5, 61.0, 5.2), fills=[F("sweden", "red", 0, 0.45)], icons=[("👥", "abitanti", (15.0, 60.0), 80)],
  labels=[("T", "dieci milioni", "≈ 10,6 MILIONI DI ABITANTI", "red", (1460, 220), 56)])
S("8", "Ma la Svezia non usa l'euro: ha la corona. E misurati in euro, negli ultimi dieci anni i suoi stipendi sono cresciuti solo del 13 per cento.",
  foto=["stoccolma"], labels=[("T", "13 per cento", "+13% IN 10 ANNI", "red", (1460, 220), 76)])
S("8", "Una volta era molto più in alto: nel 2000 la Svezia era terza, dietro solo a Lussemburgo e Danimarca.",
  vintage=(14.0, 58.0, 4.6, ["v_sweden", "v_luxembourg", "v_denmark", "v_italy", "v_finland"]), year="2000",
  labels=[("Lv", "terza", "SVEZIA, 3ª", (16.0, 61.5), 0, 56)], icons=[("🥉", "terza", (15.5, 59.5), 90)])
S("8", "E c'è una cosa che la Svezia ha in comune con l'Italia: non ha un salario minimo fissato per legge.",
  map=(18.0686, 59.3294, 10.8), start=(17.0, 60.0, 6.6), fills=[F("sweden", "red", 0, 0.25)],
  labels=[("L", "Svezia", "STOCCOLMA", "stoccolma", -60, 46), ("T", "salario minimo", "NESSUN SALARIO MINIMO", "orange", (1460, 220), 60)], pins=["stoccolma"])

# 7 FINLANDIA
S("7", "Attraversiamo il mar Baltico. Settimo posto: la Finlandia, con 50.960 euro lordi all'anno.",
  map=(25.5, 63.5, 4.9), start=(18, 60, 5.4), chapter=("Posizione 7", "Finlandia"),
  fills=[F("italy", "blue", 0, 0.5), F("sweden", "tan", 0, 0.3), F("finland", "red", 1.8)],
  labels=[("T", "50.960", "50.960 € L'ANNO", "red", (1500, 350), 86)], pins=["helsinki"], sfx=[["coin", "50.960", -8]])
S("7", "Sono circa 4.250 euro lordi al mese.", map=(26.0, 63.0, 5.2), fills=[F("finland", "red")],
  labels=[("T", "4.250", "≈ 4.250 € AL MESE", "red", (1500, 220), 80)], icons=[("💶", "mese", (25.0, 62.0), 90)])
S("7", "Nel 2025 la crescita è stata del 3,3 per cento; in dieci anni, del 26 per cento.",
  map=(25.8, 62.5, 5.5), start=(26.0, 63.0, 5.2), fills=[F("finland", "red", 0, 0.45)],
  labels=[("T", "3,3", "+3,3% NEL 2025", "red", (1500, 220), 70), ("T", "26 per cento", "+26% IN 10 ANNI", "red", (1500, 330), 70)])
S("7", "Ed è un Paese del grande Nord: oltre un terzo del suo territorio si trova a nord del circolo polare artico.",
  map=(26.0, 66.0, 4.6), fills=[F("finland", "red", 0, 0.5)], icons=[("❄️", "circolo", (26.0, 67.5), 100)],
  labels=[("L", "circolo", "CIRCOLO POLARE ARTICO", (26.0, 66.56), -40, 40)])
S("7", "Nel 2000 un finlandese guadagnava in media 26.527 euro: circa cinquemilacinquecento più di un italiano.",
  vintage=(18.0, 55.0, 3.9, ["v_finland", "v_italy", "v_sweden"]), year="2000",
  labels=[("Lv", "finlandese", "FINLANDIA", (26.0, 63.5), 0, 54), ("T", "26.527", "2000: 26.527 €", "orange", (1500, 350), 70)])
S("7", "Oggi la distanza è triplicata: quasi diciassettemila euro all'anno.", foto=["helsinki"],
  labels=[("T", "diciassettemila", "OGGI: +16.747 €", "red", (1500, 220), 80)])
S("7", "E anche qui, come in Svezia e in Italia, non c'è un salario minimo stabilito per legge.",
  map=(24.9375, 60.1708, 10.8), start=(25.5, 61.5, 6.6), fills=[F("finland", "red", 0, 0.25)],
  labels=[("L", "anche qui", "HELSINKI", "helsinki", -60, 46)], pins=["helsinki"])

# 6 GERMANIA
S("6", "Scendiamo nel cuore dell'Europa. Sesto posto: la Germania, con 56.360 euro lordi all'anno.",
  map=(10.4, 51.0, 5.6), start=(22, 58, 4.4), chapter=("Posizione 6", "Germania"),
  fills=[F("italy", "blue", 0, 0.5), F("finland", "tan", 0, 0.3), F("sweden", "tan", 0, 0.3), F("germany", "red", 1.8)],
  labels=[("T", "56.360", "56.360 € L'ANNO", "red", (1500, 350), 86)], pins=["berlino"], sfx=[["coin", "56.360", -8]])
S("6", "Fanno quasi 4.700 euro lordi al mese, e nel 2025 sono cresciuti del 4,4 per cento.",
  map=(10.6, 51.2, 5.9), fills=[F("germany", "red")],
  labels=[("T", "4.700", "≈ 4.700 € AL MESE", "red", (1500, 220), 76), ("T", "4,4", "+4,4% NEL 2025", "red", (1500, 330), 76)])
S("6", "Con quasi ottantaquattro milioni di abitanti, la Germania è il Paese più popoloso dell'Unione.",
  map=(10.0, 50.5, 5.4), start=(10.6, 51.2, 5.9), fills=[F("germany", "red", 0, 0.5)], icons=[("👥", "abitanti", (9.0, 52.0), 90)],
  labels=[("T", "ottantaquattro", "≈ 84 MILIONI DI ABITANTI", "red", (1460, 220), 56)])
S("6", "La Germania ha un salario minimo per legge: a luglio 2026 era di 2.343 euro al mese, tra i più alti d'Europa.",
  foto=["berlino"], labels=[("T", "2.343", "SALARIO MINIMO 2.343 €", "red", (1460, 220), 60)])
S("6", "Nel 2000 un lavoratore tedesco guadagnava 28.560 euro. Oggi quasi il doppio.",
  map=(13.3833, 52.5167, 10.6), start=(11.0, 51.5, 6.4), fills=[F("germany", "red", 0, 0.25)],
  labels=[("L", "tedesco", "BERLINO", "berlino", -60, 46), ("T", "28.560", "2000: 28.560 €", "orange", (1500, 220), 66),
          ("T", "doppio", "2025: 56.360 €", "red", (1500, 330), 66)], pins=["berlino"])
S("6", "E la Germania è da sempre una meta di lavoro per gli italiani: secondo la Fondazione Migrantes ci vivono quasi 855.000 connazionali.",
  foto=["francoforte"], labels=[("T", "855.000", "≈ 855.000 ITALIANI", "blue", (1460, 220), 64)])
S("6", "Un tedesco guadagna in media ventiduemila euro all'anno più di un italiano.",
  map=(11.0, 48.5, 5.2), start=(11.0, 50.5, 5.6), fills=[F("italy", "blue", 0, 0.55), F("germany", "red", 0, 0.5)],
  labels=[("T", "ventiduemila", "+22.147 €", "red", (1500, 220), 96)], sfx=[["boom", "ventiduemila", -8]])

# 5 AUSTRIA
S("5", "Poco più a sud, e siamo di nuovo al nostro confine. Quinto posto: l'Austria, con 60.727 euro lordi all'anno.",
  map=(13.5, 47.6, 6.8), start=(10.5, 50.5, 5.4), chapter=("Posizione 5", "Austria"),
  fills=[F("italy", "blue", 0, 0.5), F("germany", "tan", 0, 0.3), F("austria", "red", 1.8)],
  labels=[("T", "60.727", "60.727 € L'ANNO", "red", (1500, 350), 86)], pins=["vienna"], sfx=[["coin", "60.727", -8]])
S("5", "Sono più di cinquemila euro lordi al mese.", map=(14.0, 47.6, 7.1), fills=[F("austria", "red")],
  labels=[("T", "cinquemila", "≈ 5.060 € AL MESE", "red", (1500, 220), 80)], icons=[("💶", "mese", (14.5, 47.3), 90)])
S("5", "Nel 2000 un austriaco guadagnava 28.415 euro. In venticinque anni lo stipendio è più che raddoppiato.",
  vintage=(13.5, 47.0, 6.4, ["v_austria", "v_italy", "v_germany", "v_switzerland", "v_slovenia"]), year="2000",
  labels=[("Lv", "austriaco", "AUSTRIA", (14.2, 47.6), 0, 58), ("T", "28.415", "2000: 28.415 €", "orange", (1500, 350), 70)])
S("5", "Negli ultimi dieci anni lo stipendio austriaco è cresciuto del 45 per cento: tra i primi sei, nessuno ha fatto di più.",
  foto=["vienna"], labels=[("T", "45 per cento", "+45% IN 10 ANNI", "red", (1460, 220), 76)])
S("5", "Basta passare il Brennero: un lavoratore austriaco guadagna in media oltre ventiseimila euro all'anno più di uno italiano.",
  map=(11.5075, 47.0033, 9.6), start=(11.4, 46.6, 7.8), fills=[F("italy", "blue", 0, 0.5), F("austria", "red", 0, 0.4)],
  labels=[("L", "Brennero", "BRENNERO", "brennero", -60, 44), ("T", "ventiseimila", "+26.514 €", "red", (1500, 220), 96)],
  pins=["brennero"], sfx=[["boom", "ventiseimila", -8]])
S("5", "Come l'Italia, anche l'Austria non ha un salario minimo fissato per legge.",
  map=(16.3725, 48.2083, 10.8), start=(14.5, 47.8, 7.2), fills=[F("austria", "red", 0, 0.25)],
  labels=[("L", "Austria", "VIENNA", "vienna", -60, 46), ("T", "salario minimo", "NESSUN SALARIO MINIMO", "orange", (1460, 220), 60)], pins=["vienna"])

# 4 BELGIO
S("4", "Spostandoci verso il mare del Nord, quarto posto: il Belgio, con 61.984 euro lordi all'anno.",
  map=(4.6, 50.6, 7.2), start=(13, 48, 5.2), chapter=("Posizione 4", "Belgio"),
  fills=[F("italy", "blue", 0, 0.5), F("austria", "tan", 0, 0.3), F("germany", "tan", 0, 0.3), F("belgium", "red", 1.8)],
  labels=[("T", "61.984", "61.984 € L'ANNO", "red", (1500, 350), 86)], pins=["bruxelles"], sfx=[["coin", "61.984", -8]])
S("4", "Circa 5.165 euro lordi al mese. E un salario minimo di 2.234 euro, a luglio 2026.",
  map=(4.7, 50.6, 7.5), fills=[F("belgium", "red")],
  labels=[("T", "5.165", "≈ 5.165 € AL MESE", "red", (1500, 220), 76), ("T", "2.234", "SALARIO MINIMO 2.234 €", "red", (1460, 330), 60)])
S("4", "Il Belgio ha meno di dodici milioni di abitanti, ed è anche uno dei Paesi fondatori dell'Unione europea, come l'Italia.",
  map=(4.5, 50.6, 6.6), start=(4.7, 50.6, 7.5), fills=[F("belgium", "red", 0, 0.5), F("italy", "blue", 0, 0.5)],
  labels=[("T", "dodici milioni", "< 12 MILIONI DI ABITANTI", "red", (1460, 220), 56)], icons=[("🇪🇺", "fondatori", (3.6, 50.9), 80)])
S("4", "A Bruxelles hanno sede le principali istituzioni dell'Unione europea.", foto=["bruxelles"])
S("4", "E con il Belgio l'Italia ha un legame antico. Nel dopoguerra migliaia di italiani partirono per lavorare nelle miniere di carbone.",
  vintage=(4.6, 50.6, 7.0, ["v_belgium", "v_france", "v_netherlands", "v_germany", "v_luxembourg"]), year="1956",
  icons=[("⛏️", "miniere", (4.44, 50.40), 90)], labels=[("Lv", "Belgio", "BELGIO", (4.6, 50.85), 0, 60)])
S("4", "L'8 agosto 1956, nella miniera di Marcinelle, morirono 262 minatori: 136 erano italiani.",
  vintage=(4.4439, 50.3975, 9.0, ["v_belgium", "v_france"]), year="1956",
  labels=[("Lv", "Marcinelle", "MARCINELLE", "marcinelle", -60, 56), ("T", "136", "136 ITALIANI", "blue", (1500, 350), 76)],
  icons=[("🕯️", "morirono", (4.4439, 50.3975), 80)])
S("4", "Oggi il Belgio corre ancora: nel 2025 lo stipendio medio è cresciuto del 4 per cento, e in dieci anni del 40 per cento.",
  foto=["bruxelles2"], labels=[("T", "40 per cento", "+40% IN 10 ANNI", "red", (1460, 220), 76)])

# 3 IRLANDA
S("3", "E arriviamo al podio. Terzo posto: l'Irlanda, con 64.387 euro lordi all'anno.",
  map=(-8.0, 53.3, 6.3), start=(2, 51, 5.0), chapter=("Posizione 3", "Irlanda"),
  fills=[F("italy", "blue", 0, 0.5), F("belgium", "tan", 0, 0.3), F("ireland", "red", 1.8)],
  labels=[("T", "64.387", "64.387 € L'ANNO", "red", (1500, 350), 86)], pins=["dublino"], sfx=[["boom", "64.387", -8]])
S("3", "Fanno quasi 5.400 euro lordi al mese, con una crescita del 5 per cento nel 2025.",
  map=(-7.8, 53.3, 6.6), fills=[F("ireland", "red")],
  labels=[("T", "5.400", "≈ 5.365 € AL MESE", "red", (1500, 220), 76), ("T", "5 per cento", "+5% NEL 2025", "red", (1500, 330), 76)])
S("3", "In Irlanda vivono circa cinque milioni e quattrocentomila persone, secondo Eurostat.",
  map=(-7.9, 53.2, 6.4), start=(-7.8, 53.3, 6.6), fills=[F("ireland", "red", 0, 0.45)], icons=[("👥", "persone", (-8.6, 52.6), 80)],
  labels=[("T", "cinque milioni", "≈ 5,4 MILIONI DI ABITANTI", "red", (1460, 220), 56)])
S("3", "Una volta l'Irlanda era settima. Nel 2000 i suoi stipendi erano più vicini a quelli italiani che a quelli danesi.",
  vintage=(-4.0, 53.5, 5.0, ["v_ireland", "v_uk", "v_france", "v_denmark"]), year="2000",
  labels=[("Lv", "settima", "IRLANDA, 7ª", (-8.0, 53.3), 0, 56), ("T", "2000", "2000: 27.075 €", "orange", (1500, 350), 70)])
S("3", "Poi, in dieci anni, sono cresciuti del 44 per cento.", foto=["dublino"],
  labels=[("T", "44 per cento", "+44% IN 10 ANNI", "red", (1460, 220), 80)], sfx=[["coin", "44 per cento", -8]])
S("3", "In Irlanda il salario minimo per legge, a luglio 2026, era di 2.391 euro al mese: il secondo più alto dell'Unione.",
  map=(-6.2603, 53.3497, 10.8), start=(-7.5, 53.3, 6.8), fills=[F("ireland", "red", 0, 0.25)],
  labels=[("L", "Irlanda", "DUBLINO", "dublino", -60, 46), ("T", "2.391", "SALARIO MINIMO 2.391 €", "red", (1460, 220), 60)], pins=["dublino"])

# 2 DANIMARCA
S("2", "Secondo posto: la Danimarca, con 73.500 euro lordi all'anno.",
  map=(10.5, 56.0, 6.4), start=(-4, 54, 5.0), chapter=("Posizione 2", "Danimarca"),
  fills=[F("italy", "blue", 0, 0.5), F("ireland", "tan", 0, 0.3), F("denmark", "red", 1.8)],
  labels=[("T", "73.500", "73.500 € L'ANNO", "red", (1500, 350), 86)], pins=["copenaghen"], sfx=[["boom", "73.500", -8]])
S("2", "Sono più di seimila euro lordi al mese.", map=(10.8, 56.0, 6.7), fills=[F("denmark", "red")],
  labels=[("T", "seimila", "≈ 6.125 € AL MESE", "red", (1500, 220), 80)], icons=[("💶", "mese", (9.5, 56.2), 90)])
S("2", "Vuol dire che un danese guadagna in media più del doppio di un italiano.",
  map=(11.0, 50.0, 4.6), start=(10.8, 56.0, 6.0), fills=[F("denmark", "red", 0, 0.5), F("italy", "blue", 0, 0.55)],
  labels=[("T", "doppio", "PIÙ DEL DOPPIO", "red", (1500, 220), 90)], sfx=[["boom", "doppio", -8]])
S("2", "E la Danimarca è seconda da molto tempo: era seconda anche nel 2000, con 36.423 euro.",
  vintage=(10.5, 56.0, 6.0, ["v_denmark", "v_sweden", "v_germany"]), year="2000",
  labels=[("Lv", "seconda", "DANIMARCA, 2ª", (9.2, 56.2), 0, 56), ("T", "36.423", "2000: 36.423 €", "orange", (1500, 350), 70)])
S("2", "Nel 2025, però, è cresciuta poco: più 2,2 per cento.", foto=["copenaghen"],
  labels=[("T", "2,2", "+2,2% NEL 2025", "red", (1500, 220), 80)])
S("2", "E anche la Danimarca, come l'Italia, non ha un salario minimo fissato per legge.",
  map=(12.5683, 55.6761, 11.0), start=(11.0, 55.8, 7.0), fills=[F("denmark", "red", 0, 0.25)],
  labels=[("L", "Danimarca", "COPENAGHEN", "copenaghen", -60, 46), ("T", "salario minimo", "NESSUN SALARIO MINIMO", "orange", (1460, 220), 60)], pins=["copenaghen"])
S("2", "Ma al primo posto mancano più di dodicimila euro all'anno.",
  map=(8, 52, 5.0), start=(11, 55.5, 6.0), fills=[F("italy", "blue", 0, 0.5), F("denmark", "red", 0, 0.5)],
  labels=[("T", "dodicimila", "-12.109 €", "red", (1500, 220), 96)], icons=[("❓", "primo", (6.1, 49.8), 90)], sfx=[["riser", 0.1, -8]])

# 1 LUSSEMBURGO
S("1", "Primo posto: il Lussemburgo, con 85.609 euro lordi all'anno.",
  map=(6.13, 49.75, 8.8), start=(8, 52, 5.0), chapter=("Posizione 1", "Lussemburgo"),
  fills=[F("italy", "blue", 0, 0.5), F("denmark", "tan", 0, 0.3), F("ireland", "tan", 0, 0.3), F("luxembourg", "red", 1.8)],
  labels=[("T", "85.609", "85.609 € L'ANNO", "red", (1500, 350), 86)], pins=["lussemburgo"], sfx=[["boom", "85.609", -6]])
S("1", "Più di settemila euro lordi al mese, e due volte e mezzo lo stipendio medio italiano.",
  map=(6.13, 49.75, 9.1), fills=[F("luxembourg", "red")],
  labels=[("T", "settemila", "≈ 7.135 € AL MESE", "red", (1500, 220), 76), ("T", "due volte e mezzo", "2,5 VOLTE L'ITALIA", "red", (1500, 330), 70)],
  sfx=[["coin", "settemila", -6]])
S("1", "Secondo Eurostat, all'inizio del 2025 il Lussemburgo aveva meno di settecentomila abitanti.", foto=["lussemburgo"],
  labels=[("T", "settecentomila", "< 700.000 ABITANTI", "red", (1460, 220), 66)])
S("1", "Ed era primo già nel 2000, con 39.902 euro.",
  vintage=(6.13, 49.75, 8.2, ["v_luxembourg", "v_belgium", "v_france", "v_germany"]), year="2000",
  labels=[("Lv", "primo", "LUSSEMBURGO, 1°", (6.13, 49.95), 0, 52), ("T", "39.902", "2000: 39.902 €", "orange", (1500, 350), 70)])
S("1", "E negli ultimi dieci anni lo stipendio lussemburghese è cresciuto del 39 per cento.",
  map=(6.1, 49.7, 8.6), start=(6.13, 49.75, 9.0), fills=[F("luxembourg", "red", 0, 0.45), F("belgium", "tan", 0, 0.2), F("france", "tan", 0, 0.2), F("germany", "tan", 0, 0.2)],
  labels=[("T", "39 per cento", "+39% IN 10 ANNI", "red", (1500, 220), 80)])
S("1", "Il Lussemburgo ha anche il salario minimo più alto dell'Unione: 2.771 euro al mese, a luglio 2026.",
  map=(6.13, 49.6114, 12.0), start=(6.1, 49.75, 9.0), fills=[F("luxembourg", "red", 0, 0.2)],
  labels=[("L", "Lussemburgo", "LUSSEMBURGO", "lussemburgo", -60, 46), ("T", "2.771", "SALARIO MINIMO 2.771 €", "red", (1460, 220), 60)],
  pins=["lussemburgo"], sfx=[["coin", "2.771", -6]])
S("1", "E nel 2025 lo stipendio medio è salito ancora: più 4,4 per cento.", foto=["lussemburgo2"],
  labels=[("T", "4,4", "+4,4% NEL 2025", "red", (1500, 220), 80)])

# L'ITALIA
S("ITALIA", "E l'Italia? Dopo la Spagna e Malta, il nostro Paese è tredicesimo, con 34.213 euro lordi all'anno.",
  map=(12.5, 42.6, 5.6), start=(6, 49.5, 5.0), chapter=("E l'Italia?", "Tredicesimo posto"),
  fills=[F("italy", "blue", 1.8, 0.7), F("spain", "red", "Spagna", 0.5), F("malta", "red", "Malta", 0.7)],
  labels=[("T", "34.213", "34.213 € L'ANNO", "blue", (1500, 350), 86)], pins=["roma"], sfx=[["boom", "34.213", -8]])
S("ITALIA", "Sono circa 2.850 euro lordi al mese: sotto la media dell'Unione, che è di 41.464 euro all'anno.",
  foto=["milano"], labels=[("T", "2.850", "≈ 2.850 € AL MESE", "blue", (1500, 220), 76), ("T", "41.464", "MEDIA UE: 41.464 €", "orange", (1500, 330), 64)])
S("ITALIA", "Nel 2025 lo stipendio medio italiano è cresciuto del 2,5 per cento. Meno della media europea, che è salita del 4,3.",
  map=(12.0, 43.5, 5.8), start=(12.5, 42.6, 5.6), fills=[F("italy", "blue", 0, 0.6)],
  labels=[("T", "2,5", "ITALIA +2,5%", "blue", (1500, 220), 76), ("T", "4,3", "MEDIA UE +4,3%", "orange", (1500, 330), 70)])
S("ITALIA", "Dal 2000 al 2022 l'Italia è sempre stata decima. Poi, uno dopo l'altro, sono arrivati i sorpassi.",
  map=(12.5, 42.6, 5.4), start=(12.5, 42.6, 5.8), fills=[F("italy", "blue", 0, 0.65)],
  labels=[("T", "decima", "2000-2022: 10° POSTO", "blue", (1460, 220), 64)], icons=[("📉", "sorpassi", (13.5, 41.5), 100)])
S("ITALIA", "Nel 2023 la Slovenia. Nel 2024 la Spagna e Malta.",
  map=(5.0, 42.5, 5.0), start=(12.5, 42.6, 5.4), fills=[F("italy", "blue", 0, 0.6), F("slovenia", "red", "Slovenia", 0.6), F("spain", "red", "Spagna", 0.5), F("malta", "red", "Malta", 0.8)],
  labels=[("L", "Slovenia", "2023", (14.8, 46.15), -40, 46, True), ("L", "Spagna", "2024", (-3.7, 40.4), -40, 46, True), ("L", "Malta", "2024", (14.4, 35.9), -40, 46, True)],
  sfx=[["ding", "Slovenia", -8], ["ding", "Spagna", -8], ["ding", "Malta", -8]])
S("ITALIA", "Nel 2000 un lavoratore spagnolo guadagnava circa duemilacinquecento euro meno di un italiano. Oggi ne guadagna circa novecento di più.",
  foto=["madrid"], labels=[("T", "duemilacinquecento", "2000: -2.530 €", "orange", (1500, 220), 66), ("T", "novecento", "2025: +912 €", "red", (1500, 330), 66)])
S("ITALIA", "E Malta, l'arcipelago a sud della Sicilia, nel 2000 pagava 13.358 euro all'anno. Oggi 35.003.",
  map=(14.4, 36.5, 7.7), start=(14.0, 37.5, 6.8), fills=[F("italy", "blue", 0, 0.5), F("malta", "red", 0, 0.6)],
  labels=[("L", "Malta", "LA VALLETTA", "valletta", -60, 44), ("T", "13.358", "2000: 13.358 €", "orange", (1500, 220), 66), ("T", "35.003", "2025: 35.003 €", "red", (1500, 330), 66)],
  pins=["valletta"])
S("ITALIA", "Il fatto è che da noi gli stipendi crescono piano. Negli ultimi dieci anni lo stipendio medio italiano è salito del 17,6 per cento, contro quasi il 39 per cento della media europea.",
  foto=["valletta"], labels=[("T", "17,6", "ITALIA +17,6%", "blue", (1500, 220), 72), ("T", "39 per cento", "MEDIA UE +38,7%", "orange", (1500, 330), 64)])
S("ITALIA", "Solo la Grecia e la Svezia hanno fatto meno.",
  map=(18.0, 52.0, 4.0), start=(14.0, 46.0, 4.4), fills=[F("italy", "blue", 0, 0.6), F("greece", "red", "Grecia", 0.55), F("sweden", "red", "Svezia", 0.55)],
  labels=[("L", "Grecia", "GRECIA +10%", (22.5, 39.5), -40, 40, True), ("L", "Svezia", "SVEZIA +13%", (15.5, 62.0), -40, 40, True)])
S("ITALIA", "E dietro di noi c'è chi corre. La Lituania, nel 2000, aveva stipendi pari a un sesto dei nostri. Oggi le mancano poco più di duemila euro.",
  map=(23.9, 55.3, 6.2), start=(12.5, 45.0, 4.6), fills=[F("italy", "blue", 0, 0.55), F("lithuania", "red", "Lituania", 0.55)],
  labels=[("T", "sesto", "2000: 3.499 €", "orange", (1500, 220), 66), ("T", "duemila", "2025: 32.170 €", "red", (1500, 330), 66)], pins=["vilnius"])
S("ITALIA", "E solo nel 2025 è cresciuta del 9,7 per cento.", foto=["vilnius"],
  labels=[("T", "9,7", "+9,7% NEL 2025", "red", (1500, 220), 80)])
S("ITALIA", "C'è anche il costo della vita. Secondo Eurostat, nel 2024 i prezzi pagati dalle famiglie in Italia erano poco sotto la media europea, ma più alti che in Slovenia, Spagna e Malta.",
  map=(9.0, 42.0, 4.6), start=(12.5, 42.6, 5.4), fills=[F("italy", "blue", 0, 0.6), F("slovenia", "red", "Slovenia", 0.5), F("spain", "red", "Spagna", 0.5), F("malta", "red", "Malta", 0.8)],
  icons=[("🛒", "prezzi", (12.0, 43.0), 90)], labels=[("T", "prezzi", "PREZZI: ITALIA 98 (UE 100)", "blue", (1420, 220), 56)])
S("ITALIA", "Quindi in quei Paesi lo stipendio non è solo più alto: con gli stessi euro si compra anche un po' di più.",
  foto=["napoli"])
S("ITALIA", "E l'Italia è uno dei cinque Paesi dell'Unione senza un salario minimo fissato per legge, insieme a Danimarca, Svezia, Finlandia e Austria.",
  map=(14.0, 53.0, 3.9), start=(12.5, 45.0, 4.6),
  fills=[F("italy", "blue", 0, 0.65), F("denmark", "orange", "Danimarca", 0.55), F("sweden", "orange", "Svezia", 0.55), F("finland", "orange", "Finlandia", 0.55), F("austria", "orange", "Austria", 0.55)],
  labels=[("T", "cinque", "5 PAESI SENZA SALARIO MINIMO", "blue", (1400, 220), 54)])

# CHIUSURA
S("CHIUSURA", "Numeri alla mano, gli stipendi più alti d'Europa restano a nord delle Alpi, dal Lussemburgo alla Danimarca.",
  map=(10, 52, 4.2), start=(12.5, 45, 4.6), fills=[F("italy", "blue", 0, 0.55)] + [F(g, "red", 0.3, 0.45) for g in ["luxembourg", "denmark", "ireland", "belgium", "austria", "germany", "finland", "sweden", "france", "slovenia"]])
S("CHIUSURA", "E tu, in questi anni, hai visto crescere il tuo stipendio? Raccontacelo nei commenti. E se ti piace scoprire l'Italia e il mondo mappa per mappa, iscriviti al canale.",
  foto=["chiusura1", "chiusura2", "chiusura3", "chiusura4"])
S("CHIUSURA", "Ci vediamo alla prossima classifica.", map=(12.4, 42.2, 5.6), fills=[F("italy", "blue", 0, 0.5)], fine=True)

GEOMS = {"italy": {"country": "Italy"}, "slovenia": {"country": "Slovenia"}, "france": {"country": "France"}, "sweden": {"country": "Sweden"},
         "finland": {"country": "Finland"}, "germany": {"country": "Germany"}, "austria": {"country": "Austria"}, "belgium": {"country": "Belgium"},
         "ireland": {"country": "Ireland"}, "denmark": {"country": "Denmark"}, "luxembourg": {"country": "Luxembourg"}, "spain": {"country": "Spain"},
         "malta": {"country": "Malta"}, "lithuania": {"country": "Lithuania"}, "greece": {"country": "Greece"}, "netherlands": {"country": "Netherlands"},
         "croatia": {"country": "Croatia"}, "switzerland": {"country": "Switzerland"}, "uk": {"country": "United Kingdom"}}
TOP10 = ["lubiana", "parigi", "stoccolma", "helsinki", "berlino", "vienna", "bruxelles", "dublino", "copenaghen", "lussemburgo"]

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
            sc.setdefault("routes", []).append({"id": rid, "at": quando(frase, w), "dur": 2.5, "pts": pts})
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
          "fonti": "Eurostat nama_10_fte, earn_mw_cur, prc_ppp_ind, demo_pjan; Fondazione Migrantes RIM 2026; Wikipedia", "geoms": geoms, "scenes": S_}
    json.dump(sb, open(os.path.join(QUI, "storyboard.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    # copione.md
    out, prev = ["# Gli stipendi più alti d'Europa — copione\n"], None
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
