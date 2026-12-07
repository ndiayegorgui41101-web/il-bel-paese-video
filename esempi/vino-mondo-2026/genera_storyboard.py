#!/usr/bin/env python3
"""I 10 Paesi che producono più vino al mondo (OIV, prime stime 2026) -> storyboard.json + copione.md
Una scena = 1-2 frasi. Ogni scena è scritta qui (contenuto) con il suo visivo (mappa, stradale, antica, foto).
Fonte dei numeri: OIV, "World Wine Production Outlook - First estimates 2026" e comunicato stampa del 18/11/2026
(tabelle 1-3: produzione in milioni di ettolitri 2021-2026, variazioni, media 5 anni; note sul clima: Copernicus,
Météo-France, Aeronautica Militare). Italiani in Argentina: Fondazione Migrantes, Rapporto Italiani nel Mondo 2026.
Unesco Langhe-Roero e Monferrato (2014) e Colline del Prosecco (2019), Stellenbosch, Mendoza: Wikipedia it.
Coordinate: Wikipedia it (wiki/coords.json, 7/12/2026); Madrid da Wikidata (la voce it arrotonda).
Colori: Italia sempre blu; il Paese della posizione in rosso, quelli già svelati in beige.
Uso: python3 genera_storyboard.py [--elenco]"""
import json, os, re, sys, subprocess
QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, "..", "..", "sistema"))
from numeri_it import tts

# coordinate (lon, lat) da Wikipedia it (wiki/coords.json, 7/12/2026)
P = {"roma": (12.482778, 41.893056), "parigi": (2.351944, 48.856667), "bordeaux": (-0.578334, 44.838611),
     "madrid": (-3.703333, 40.416944), "logrono": (-2.45, 42.466667), "napa": (-122.298889, 38.304722),
     "stellenbosch": (18.86, -33.92), "capo": (18.4227, -33.9264), "mendoza": (-68.844444, -32.889722),
     "santiago": (-70.650333, -33.437833), "adelaide": (138.601, -34.916667), "canberra": (149.133333, -35.3),
     "treviri": (6.63935, 49.75565), "coblenza": (7.597778, 50.359722), "porto": (-8.633333, 41.15), "lisbona": (-9.183333, 38.7),
     "berlino": (13.383333, 52.516667), "washington": (-77.036667, 38.895111), "buenosaires": (-58.371944, -34.608333),
     "langhe": (7.994167, 44.651944), "alba": (8.025636, 44.691542), "prosecco": (12.2261, 45.953), "valdobbiadene": (12.014165, 45.9163),
     "montalcino": (11.489167, 43.059167)}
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



# INTRO — ESPERIMENTO 07/12: leva del titolo "duello Italia-Francia" in forma di domanda (il resto come la scelta di base)
S("INTRO", "Ogni anno, in mezzo mondo, si raccoglie l'uva. E alla fine qualcuno fa i conti: chi ha prodotto più vino?",
  map=(10, 15, 2.7), start=(10, 20, 1.9), icons=[("🍇", "uva", (10, 44), 110), ("🍷", "vino", (-100, 38), 100), ("🍷", "conti", (140, -30), 90)],
  sfx=[["riser", 0.05, -8], ["boom", "vino?", -8]])
S("INTRO", "A novembre l'OIV, l'Organizzazione internazionale della vigna e del vino, ha pubblicato le prime stime della vendemmia 2026.",
  foto=["intro1", "intro2", "intro3", "intro4"], labels=[("T", "OIV", "OIV · STIME 2026", "blue", (1500, 220), 80)])
S("INTRO", "Nel mondo si sono prodotti circa 225 milioni di ettolitri di vino: più o meno come nel 2025, e per il quarto anno di fila sotto la media.",
  map=(10, 15, 2.9), start=(10, 15, 2.6), fills=[F("italy", "blue", 0, 0.6)],
  labels=[("T", "225 milioni", "225 MILIONI DI ETTOLITRI", "blue", (1460, 220), 74)], sfx=[["boom", "225 milioni", -8]])
S("INTRO", "Oggi vediamo i dieci Paesi che ne producono di più, dal decimo al primo.",
  map=(10, 12, 2.8), fills=[F("italy", "blue", 0, 0.6)], pins_all=True,
  labels=[("T", "dieci Paesi", "TOP 10 DEL VINO", "blue", (1500, 220), 90)], sfx=[["boom", "dieci Paesi", -8]])
S("INTRO", "E per il primo posto c'è una sfida che dura da anni, proprio qui accanto a noi. Nel 2023 era finita in un modo. E quest'anno?",
  map=(5.5, 45.5, 5.0), start=(10, 30, 3.2), fills=[F("italy", "blue", 0, 0.6), F("france", "red", "accanto", 0.5)],
  icons=[("❓", "primo posto", (3.0, 46.5), 100), ("❓", "quest'anno", (12.8, 42.6), 100)])

# 10 PORTOGALLO
S("10", "Decimo posto, sulla punta occidentale dell'Europa: il Portogallo, con 6,7 milioni di ettolitri.",
  map=(-8.0, 39.7, 6.3), start=(5, 44, 4.4), chapter=("Posizione 10", "Portogallo"),
  fills=[F("italy", "blue", 0, 0.5), F("portugal", "red", 1.8)],
  labels=[("T", "6,7", "6,7 MILIONI DI HL", "red", (1500, 350), 80)], pins=["lisbona"], sfx=[["coin", "6,7", -8]])
S("10", "Un ettolitro sono cento litri: quindi parliamo di circa 670 milioni di litri di vino.",
  map=(-8.0, 39.9, 6.6), fills=[F("portugal", "red")], labels=[("T", "670 milioni", "≈ 670 MILIONI DI LITRI", "red", (1500, 220), 72)],
  icons=[("🍷", "litri", (-7.6, 40.4), 90)])
S("10", "E rispetto al 2025 la produzione portoghese è cresciuta del 12 per cento: le piogge dell'inverno hanno riempito di nuovo le riserve d'acqua dei terreni.",
  foto=["douro"], labels=[("T", "12 per cento", "+12% SUL 2025", "red", (1500, 220), 80)], sfx=[["ding", "12 per cento", -8]])
S("10", "Sulla cartina, poco più a nord, c'è la città di Porto, alla foce del fiume Douro.",
  map=(-8.62, 41.15, 11.6), start=(-8.4, 40.6, 8.0), street=True,
  labels=[("L", "Porto", "PORTO", "porto", -60, 46)], pins=["porto"])
S("10", "Subito fuori dalla classifica c'è la Russia, con 5,4 milioni di ettolitri. Della Cina, invece, non ci sono ancora i dati del 2026: nel 2025 si era fermata a 2,2 milioni.",
  map=(75, 45, 2.9), start=(10, 45, 3.4), fills=[F("italy", "blue", 0, 0.5), F("russia", "tan", "Russia", 0.5), F("china", "tan", "Cina", 0.5)],
  labels=[("L", "Russia", "RUSSIA 5,4", (60, 58), -40, 42, True), ("L", "Cina", "CINA: DATI 2026 N.D.", (103, 34), -40, 40, True)])

# 9 GERMANIA
S("9", "Spostandoci verso il centro dell'Europa, nono posto: la Germania, con 8 milioni di ettolitri.",
  map=(10.4, 51.0, 5.9), start=(-8, 40, 4.6), chapter=("Posizione 9", "Germania"),
  fills=[F("italy", "blue", 0, 0.5), F("portugal", "tan", 0, 0.4), F("germany", "red", 1.8)],
  labels=[("T", "8 milioni", "8 MILIONI DI HL", "red", (1500, 350), 80)], pins=["berlino"], sfx=[["coin", "8 milioni", -8]])
S("9", "È il Paese più a nord di questa classifica. E rispetto al 2025 la sua produzione è cresciuta del 6 per cento.",
  map=(10.4, 51.2, 5.4), start=(10.4, 51.0, 5.9), fills=[F("germany", "red")], labels=[("T", "6 per cento", "+6% SUL 2025", "red", (1500, 220), 80)],
  icons=[("🧭", "nord", (10.4, 54.6), 80)])
S("9", "Sulla cartina, qui vicino a Treviri, scorre la Mosella, tra colline coperte di vigne.",
  map=(6.9, 49.9, 8.6), start=(9.0, 50.5, 6.4), fills=[F("germany", "red", 0, 0.35)],
  labels=[("L", "Treviri", "TREVIRI", "treviri", -60, 44), ("L", "Mosella", "MOSELLA", (7.15, 50.02), -40, 40)], pins=["treviri"])
S("9", "Anche in Germania l'estate è stata calda e secca. L'uva è maturata in fretta, e la vendemmia è arrivata molto presto.",
  foto=["mosel"])
S("9", "E tra i Paesi europei fuori dai primi dieci, la crescita più forte è della Romania: più 40 per cento rispetto al 2025.",
  map=(20.0, 46.5, 5.2), start=(10.4, 51.0, 5.0), fills=[F("italy", "blue", 0, 0.5), F("germany", "tan", 0, 0.4), F("romania", "orange", "Romania", 0.55)],
  labels=[("L", "Romania", "ROMANIA +40%", (25.0, 45.9), -40, 42, True)], sfx=[["ding", "40 per cento", -8]])

# 8 AUSTRALIA
S("8", "Ora facciamo un salto dall'altra parte del mondo. Ottavo posto: l'Australia, con 9,1 milioni di ettolitri.",
  map=(134, -27, 4.0), start=(60, 10, 2.6), chapter=("Posizione 8", "Australia"),
  fills=[F("italy", "blue", 0, 0.5), F("australia", "red", 2.0)],
  labels=[("T", "9,1", "9,1 MILIONI DI HL", "red", (1500, 350), 80)], pins=["canberra"], sfx=[["coin", "9,1", -8]])
S("8", "Ed è il calo più forte tra i primi dieci: meno 19 per cento rispetto al 2025.",
  map=(134, -28, 4.3), fills=[F("australia", "red")], labels=[("T", "19 per cento", "-19% SUL 2025", "red", (1500, 220), 84)],
  sfx=[["boom", "19 per cento", -8]], icons=[("📉", "calo", (128, -24), 100)])
S("8", "Quest'anno è mancata la pioggia, a fine primavera sono arrivate le gelate, poi le ondate di calore e in alcune zone perfino le alluvioni.",
  foto=["barossa"])
S("8", "Le vigne australiane stanno soprattutto nel sud del Paese: in Australia Meridionale, qui intorno ad Adelaide, e negli Stati di Victoria e del Nuovo Galles del Sud.",
  map=(141, -35, 5.3), start=(134, -28, 4.3), fills=[F("australia", "red", 0, 0.35)],
  labels=[("L", "Adelaide", "ADELAIDE", "adelaide", -60, 44)], pins=["adelaide"])
S("8", "E qui la vendemmia si chiude nella prima metà dell'anno: quando da noi è inverno o primavera, nell'emisfero sud si raccoglie l'uva.",
  map=(70, 2, 2.85), start=(141, -35, 4.0), fills=[F("italy", "blue", 0, 0.5), F("australia", "red", 0, 0.45)],
  icons=[("❄️", "inverno", (12.5, 46), 90), ("🍇", "uva", (134, -26), 100)])
S("8", "Nel complesso, l'emisfero sud ha prodotto 47 milioni di ettolitri: circa il 21 per cento del vino del mondo.",
  map=(40, 2, 2.8), start=(70, 2, 2.85), fills=[F("australia", "red", 0, 0.5), F("chile", "orange", 0.6, 0.5), F("argentina", "orange", 0.6, 0.5), F("southafrica", "orange", 0.6, 0.5)],
  labels=[("T", "21 per cento", "EMISFERO SUD ≈ 21%", "orange", (1500, 220), 70)])

# 7 CILE
S("7", "Settimo posto, in Sud America: il Cile, con 9,5 milioni di ettolitri.",
  map=(-71.0, -35.5, 4.6), start=(-30, -20, 2.8), chapter=("Posizione 7", "Cile"),
  fills=[F("italy", "blue", 0, 0.5), F("australia", "tan", 0, 0.4), F("chile", "red", 1.8)],
  labels=[("T", "9,5", "9,5 MILIONI DI HL", "red", (1500, 350), 80)], pins=["santiago"], sfx=[["coin", "9,5", -8]])
S("7", "Il Cile è una striscia di terra lunghissima, stretta tra le Ande e l'oceano Pacifico.",
  map=(-71.0, -33.0, 4.0), start=(-71.0, -35.5, 4.6), fills=[F("chile", "red")],
  labels=[("L", "Ande", "ANDE", (-68.5, -30.0), 0, 40), ("L", "Pacifico", "OCEANO PACIFICO", (-80.0, -33.0), 0, 40)])
S("7", "Quest'anno la produzione è risalita del 13 per cento. Ma per il terzo anno di fila resta bassa, per il caldo e la scarsità d'acqua.",
  foto=["chile"], labels=[("T", "13 per cento", "+13% SUL 2025", "red", (1500, 220), 80)])
S("7", "E qui, sulla cartina, c'è la capitale, Santiago, con le vigne tutto intorno nelle valli tra le montagne.",
  map=(-70.65, -33.44, 8.4), start=(-71.0, -34.0, 6.0), fills=[F("chile", "red", 0, 0.3)],
  labels=[("L", "Santiago", "SANTIAGO", "santiago", -60, 46)], pins=["santiago"])

# 6 ARGENTINA
S("6", "Sesto posto, appena dall'altra parte delle Ande: l'Argentina, con 9,7 milioni di ettolitri.",
  map=(-65.5, -36.0, 4.4), start=(-70.6, -33.4, 6.0), chapter=("Posizione 6", "Argentina"),
  fills=[F("italy", "blue", 0, 0.5), F("chile", "tan", 0, 0.4), F("argentina", "red", 1.8)],
  labels=[("T", "9,7", "9,7 MILIONI DI HL", "red", (1500, 350), 80)], pins=["buenosaires"], sfx=[["coin", "9,7", -8]])
S("6", "Al Cile mancano appena duecentomila ettolitri per superarla.",
  map=(-68.5, -34.0, 5.0), fills=[F("chile", "tan", 0, 0.5), F("argentina", "red")],
  labels=[("T", "duecentomila", "DIFFERENZA: 0,2 MILIONI", "orange", (1500, 220), 66)])
S("6", "La regione del vino più importante è Mendoza, ai piedi delle Ande. E quest'anno proprio lì gelate e grandine hanno colpito le vigne: la produzione argentina è scesa del 10 per cento.",
  map=(-68.84, -32.89, 8.0), start=(-66, -34, 5.4), fills=[F("argentina", "red", 0, 0.3)],
  labels=[("L", "Mendoza", "MENDOZA", "mendoza", -60, 46), ("T", "10 per cento", "-10% SUL 2025", "red", (1500, 220), 80)], pins=["mendoza"])
S("6", "Ogni anno, a Mendoza, si celebra la Festa della Vendemmia, e si incorona perfino una regina della vendemmia.",
  foto=["mendoza"])
S("6", "E in Argentina l'Italia è di casa: secondo la Fondazione Migrantes, ci vivono più di un milione di cittadini italiani. Nessun altro Paese al mondo ne ha di più.",
  map=(-62, -35, 4.2), start=(-30, 10, 2.6), fills=[F("italy", "blue", 0, 0.6), F("argentina", "red", 0, 0.5)],
  labels=[("T", "un milione", "+1 MILIONE DI ITALIANI", "blue", (1460, 220), 70)], icons=[("🇮🇹", "italiano", (-61, -33), 90)])

# 5 SUDAFRICA
S("5", "Quinto posto: il Sudafrica, con 11,3 milioni di ettolitri.",
  map=(24.0, -29.5, 5.2), start=(-40, -25, 2.8), chapter=("Posizione 5", "Sudafrica"),
  fills=[F("italy", "blue", 0, 0.5), F("argentina", "tan", 0, 0.4), F("chile", "tan", 0, 0.4), F("southafrica", "red", 1.8)],
  labels=[("T", "11,3", "11,3 MILIONI DI HL", "red", (1500, 350), 80)], sfx=[["coin", "11,3", -8]])
S("5", "È la vendemmia più abbondante degli ultimi dieci anni. E con questa il Sudafrica ha superato Argentina e Australia: oggi è il primo produttore dell'emisfero sud.",
  map=(40, 2, 2.8), start=(24.0, -29.5, 5.0), fills=[F("southafrica", "red", 0, 0.6), F("argentina", "tan", "Argentina", 0.5), F("australia", "tan", "Australia", 0.5), F("chile", "tan", 0, 0.4)],
  labels=[("T", "dieci anni", "RECORD DA 10 ANNI", "red", (1500, 220), 76)], icons=[("🏆", "primo produttore", (24, -24), 100)])
S("5", "Merito di un inizio di stagione favorevole, e delle piogge di febbraio, che hanno dato acqua alle vigne.",
  foto=["stellenbosch"], labels=[("T", "febbraio", "+10% SUL 2025", "red", (1500, 220), 80)])
S("5", "La zona del vino più importante è vicino a Città del Capo: è il distretto delle Cape Winelands, con Stellenbosch, Paarl e Franschhoek.",
  map=(18.75, -33.85, 8.6), start=(21, -32, 6.0), fills=[F("southafrica", "red", 0, 0.3)],
  labels=[("L", "Città del Capo", "CITTÀ DEL CAPO", "capo", -60, 42), ("L", "Stellenbosch", "STELLENBOSCH", "stellenbosch", 60, 40)], pins=["capo", "stellenbosch"])
S("5", "Stellenbosch fu fondata nel 1679 dal governatore olandese Simon van der Stel. Poi arrivarono anche i francesi ugonotti, e furono soprattutto loro a cominciare a coltivare la vite nella valle.",
  vintage=(18.9, -33.9, 7.0, ["v_southafrica"]), year="1679",
  labels=[("Lv", "Stellenbosch", "STELLENBOSCH", (18.86, -33.92), -50, 56)])

# 4 STATI UNITI
S("4", "Quarto posto, con un bel salto in avanti: gli Stati Uniti, con 19 milioni di ettolitri.",
  map=(-98, 39, 3.9), start=(-30, 10, 2.6), chapter=("Posizione 4", "Stati Uniti"),
  fills=[F("italy", "blue", 0, 0.5), F("southafrica", "tan", 0, 0.4), F("usa", "red", 1.8)],
  labels=[("T", "19 milioni", "19 MILIONI DI HL", "red", (1500, 350), 80)], pins=["washington"], sfx=[["coin", "19 milioni", -8]])
S("4", "Lo Stato del vino è la California: secondo l'OIV è la principale zona di produzione del Paese.",
  map=(-119.5, 37.0, 5.6), start=(-98, 39, 3.9), fills=[F("usa", "red", 0, 0.45)],
  labels=[("L", "California", "CALIFORNIA", (-119.5, 37.2), 0, 50)], icons=[("🍇", "vino", (-121, 39.5), 90)])
S("4", "Qui siamo nella valle di Napa, a nord di San Francisco: una delle mete del turismo del vino più conosciute d'America.",
  foto=["napa"])
S("4", "Ma per il terzo anno di fila la vendemmia americana è stata piccola: meno 5 per cento rispetto al 2025, e il 18 per cento sotto la media degli ultimi cinque anni.",
  map=(-122.3, 38.3, 8.4), start=(-120, 37.5, 6.0), fills=[F("usa", "red", 0, 0.3)],
  labels=[("L", "americana", "NAPA", "napa", -60, 46), ("T", "5 per cento", "-5% SUL 2025", "red", (1500, 220), 76), ("T", "18 per cento", "-18% SULLA MEDIA", "orange", (1500, 340), 66)], pins=["napa"])
S("4", "La pioggia e il vento forte sono arrivati proprio quando le viti erano in fiore.",
  foto=["napa2"])
S("4", "E dal quarto al terzo posto il salto è grande: più di 13 milioni di ettolitri.",
  map=(-45, 40, 3.0), start=(-98, 39, 3.6), fills=[F("usa", "red", 0, 0.5), F("spain", "red", "salto", 0.5)],
  labels=[("T", "13 milioni", "+13,6 MILIONI DI HL", "orange", (1500, 220), 70)], sfx=[["riser", "salto", -8]])

# 3 SPAGNA
S("3", "Torniamo in Europa. Terzo posto: la Spagna, con 32,6 milioni di ettolitri.",
  map=(-3.7, 40.2, 5.9), start=(-30, 40, 3.4), chapter=("Posizione 3", "Spagna"),
  fills=[F("italy", "blue", 0, 0.5), F("portugal", "tan", 0, 0.4), F("spain", "red", 1.8)],
  labels=[("T", "32,6", "32,6 MILIONI DI HL", "red", (1500, 350), 80)], pins=["madrid"], sfx=[["coin", "32,6", -8]])
S("3", "Rispetto al 2025 è cresciuta del 13 per cento: quasi quattro milioni di ettolitri in più.",
  map=(-3.7, 40.3, 6.2), fills=[F("spain", "red")], labels=[("T", "13 per cento", "+13% SUL 2025", "red", (1500, 220), 80)],
  icons=[("📈", "cresciuta", (-4.5, 41.5), 100)])
S("3", "E tra i primi quattro della classifica, è l'unico Paese con una vendemmia sopra la media degli ultimi cinque anni.",
  map=(-30, 40, 2.9), start=(-3.7, 40.3, 5.0), fills=[F("spain", "red", 0, 0.6), F("italy", "blue", 0, 0.5), F("france", "tan", 0, 0.4), F("usa", "tan", 0, 0.4)],
  labels=[("L", "unico", "SPAGNA +2% SULLA MEDIA", (-3.7, 40.3), -40, 38, True)])
S("3", "Una ripresa che arriva dopo tre vendemmie piccole, colpite dalla siccità.",
  foto=["rioja"])
S("3", "Qui siamo nella Rioja, nel nord della Spagna, intorno a Logroño.",
  map=(-2.45, 42.47, 9.6), start=(-3.2, 41.5, 6.8), fills=[F("spain", "red", 0, 0.3)],
  labels=[("L", "Logroño", "LOGROÑO", "logrono", -60, 46)], pins=["logrono"])
S("3", "E anche in Spagna il caldo ha anticipato tutto: secondo l'OIV, è stata una delle vendemmie più precoci di sempre.",
  foto=["lamancha"])
S("3", "Restano due Paesi. E la sfida per il primo posto, come quasi ogni anno, è tra noi e i nostri vicini.",
  map=(6.5, 45.0, 5.0), start=(-3.7, 40.4, 5.4), fills=[F("italy", "blue", 0, 0.6), F("france", "red", 0.6, 0.5), F("spain", "tan", 0, 0.4)],
  icons=[("❓", "primo posto", (2.5, 46.6), 100), ("❓", "vicini", (12.8, 42.6), 100)], sfx=[["riser", "sfida", -8]])

# 2 FRANCIA
S("2", "Secondo posto: la Francia, con 36,5 milioni di ettolitri.",
  map=(2.4, 46.6, 5.8), start=(6.5, 45.0, 4.6), chapter=("Posizione 2", "Francia"),
  fills=[F("italy", "blue", 0, 0.5), F("spain", "tan", 0, 0.4), F("france", "red", 1.8)],
  labels=[("T", "36,5", "36,5 MILIONI DI HL", "red", (1500, 350), 80)], pins=["parigi"], sfx=[["coin", "36,5", -8]])
S("2", "Rispetto al 2025 è cresciuta un poco, del 2 per cento. Ma per il terzo anno di fila la vendemmia francese resta bassa: il 10 per cento sotto la media degli ultimi cinque anni.",
  map=(2.4, 46.7, 6.1), fills=[F("france", "red")],
  labels=[("T", "2 per cento", "+2% SUL 2025", "red", (1500, 220), 76), ("T", "10 per cento", "-10% SULLA MEDIA", "orange", (1500, 340), 66)])
S("2", "Secondo il servizio europeo Copernicus, quella del 2026 è stata l'estate più calda mai registrata nell'Europa occidentale.",
  map=(3.0, 46.0, 4.9), start=(2.4, 46.7, 6.0), fills=[F("france", "red", 0, 0.5), F("spain", "tan", 0, 0.4), F("portugal", "tan", 0, 0.4), F("italy", "blue", 0, 0.5)],
  icons=[("🌡️", "estate", (2.0, 47.5), 110)])
S("2", "L'estate del 2026 in Francia è stata caldissima: secondo Météo-France, tra giugno e agosto le temperature sono state 3,6 gradi sopra la media degli anni dal 1991 al 2020.",
  foto=["bordeaux"], labels=[("T", "3,6", "+3,6 °C D'ESTATE", "red", (1500, 220), 80)], sfx=[["boom", "3,6", -8]])
S("2", "Qui siamo a Saint-Émilion, vicino a Bordeaux, nel sud-ovest della Francia.",
  map=(-0.4, 44.9, 8.4), start=(1.5, 46.0, 6.0), fills=[F("france", "red", 0, 0.3)],
  labels=[("L", "Bordeaux", "BORDEAUX", "bordeaux", -60, 46)], pins=["bordeaux"])
S("2", "E poco più in alto sulla cartina, a est di Parigi, c'è la Champagne.",
  foto=["champagne"])
S("2", "Una volta, però, il primo posto era loro. Nel 2023 la Francia aveva prodotto 47,2 milioni di ettolitri, e l'Italia solo 38,3.",
  vintage=(7.0, 45.0, 5.6, ["v_france", "v_italy", "v_spain", "v_switzerland"]), year="2023",
  labels=[("Lv", "Francia", "FRANCIA 47,2", (2.4, 46.8), 0, 54), ("Lv", "Italia", "ITALIA 38,3", (12.6, 42.8), 0, 54)])
S("2", "Quest'anno, invece, alla Francia mancano 4,5 milioni di ettolitri per il primo posto.",
  map=(7.0, 45.0, 5.2), start=(7.0, 45.0, 4.8), fills=[F("france", "red", 0, 0.5), F("italy", "blue", 0, 0.6)],
  labels=[("T", "4,5", "-4,5 MILIONI DI HL", "red", (1500, 220), 80)], sfx=[["riser", "primo posto", -8]])

# 1 ITALIA
S("1", "Primo posto: l'Italia, con 41 milioni di ettolitri. Il nostro Paese è il primo produttore di vino al mondo.",
  map=(12.5, 42.4, 5.8), start=(7.0, 45.0, 4.6), chapter=("Posizione 1", "Italia"),
  fills=[F("france", "tan", 0, 0.4), F("spain", "tan", 0, 0.4), F("italy", "blue", 1.8, 0.75)],
  labels=[("T", "41 milioni", "41 MILIONI DI HL", "blue", (1500, 350), 86)], pins=["roma"], sfx=[["boom", "41 milioni", -6], ["coin", "primo produttore", -8]])
S("1", "Sono circa quattro miliardi e cento milioni di litri: più o meno cinque miliardi e mezzo di bottiglie da tre quarti.",
  foto=["cantina"], labels=[("T", "cinque miliardi", "≈ 5,5 MILIARDI DI BOTTIGLIE", "blue", (1460, 220), 62)])
S("1", "Vuol dire circa il 18 per cento di tutto il vino del mondo. E insieme, Italia, Francia e Spagna ne fanno quasi la metà.",
  map=(10, 25, 2.8), start=(12.5, 42.4, 5.0), fills=[F("italy", "blue", 0, 0.7), F("france", "red", "Francia", 0.5), F("spain", "red", "Spagna", 0.5)],
  labels=[("T", "18 per cento", "ITALIA ≈ 18% DEL MONDO", "blue", (1460, 220), 64), ("T", "metà", "PODIO ≈ 49%", "red", (1460, 340), 64)])
S("1", "Ma non è stata un'annata facile. Rispetto al 2025 la produzione italiana è scesa dell'8 per cento.",
  map=(12.5, 42.4, 5.6), start=(10, 30, 3.6), fills=[F("italy", "blue", 0, 0.7)],
  labels=[("T", "8 per cento", "-8% SUL 2025", "blue", (1500, 220), 80)], icons=[("📉", "scesa", (14.5, 41.0), 100)])
S("1", "Secondo l'OIV è la seconda vendemmia più piccola dal 2000. Più piccola è stata solo quella del 2023.",
  vintage=(12.5, 42.4, 5.4, ["v_italy", "v_france", "v_switzerland", "v_austria", "v_slovenia", "v_croatia"]), year="2023",
  labels=[("Lv", "2023", "2023: 38,3", (12.6, 43.0), 0, 54)])
S("1", "E rispetto alla media degli ultimi cinque anni, la produzione italiana è più bassa del 10 per cento.",
  map=(12.2, 42.6, 5.9), start=(12.5, 42.4, 5.4), fills=[F("italy", "blue", 0, 0.6)],
  labels=[("T", "10 per cento", "-10% SULLA MEDIA", "blue", (1500, 220), 76)])
S("1", "Secondo l'Aeronautica Militare, in Italia l'estate è stata 2,8 gradi più calda della media degli anni dal 1991 al 2020.",
  foto=["vendemmia"], labels=[("T", "2,8", "+2,8 °C D'ESTATE", "blue", (1500, 220), 80)], sfx=[["boom", "2,8", -8]])
S("1", "E con il caldo e la siccità l'uva è maturata prima: anche da noi la vendemmia è arrivata in anticipo.",
  map=(12.2, 42.8, 6.2), start=(12.5, 42.4, 5.6), fills=[F("italy", "blue", 0, 0.6)],
  icons=[("☀️", "caldo", (14.8, 41.2), 100), ("🍇", "uva", (11.0, 44.0), 90)])
S("1", "Una volta le vendemmie italiane erano più grandi: nel 2021 avevamo prodotto più di 50 milioni di ettolitri.",
  map=(12.5, 42.4, 5.5), start=(12.5, 42.4, 5.9), fills=[F("italy", "blue", 0, 0.6)],
  labels=[("T", "2021", "2021: 50,2 MILIONI", "orange", (1500, 220), 70), ("T", "50 milioni", "2026: 41,0 MILIONI", "blue", (1500, 340), 70)])
S("1", "E da noi le vigne fanno anche il paesaggio. Spostandoci in Piemonte, ecco le Langhe.",
  map=(8.0, 44.65, 8.8), start=(10.5, 44.0, 6.4), fills=[F("italy", "blue", 0, 0.35)],
  labels=[("L", "Langhe", "LANGHE", "langhe", -60, 46)], pins=["langhe"])
S("1", "Dal 2014 le Langhe, il Roero e il Monferrato sono patrimonio dell'umanità Unesco.",
  foto=["langhe", "langhe2"], labels=[("T", "2014", "UNESCO 2014", "blue", (1500, 220), 80)])
S("1", "E dal 2019 lo sono anche le colline del Prosecco di Conegliano e Valdobbiadene, in Veneto.",
  map=(12.1, 45.93, 9.4), start=(9.0, 45.2, 6.4), fills=[F("italy", "blue", 0, 0.35)],
  labels=[("L", "Valdobbiadene", "VALDOBBIADENE", "valdobbiadene", -60, 44), ("T", "2019", "UNESCO 2019", "blue", (1500, 220), 80)], pins=["valdobbiadene"])
S("1", "Sono colline ripide, e i filari seguono la forma del terreno.",
  foto=["prosecco", "prosecco2"])
S("1", "E da Nord a Sud le vigne continuano: qui, per esempio, siamo a Montalcino, in Toscana.",
  foto=["montalcino"])

# CHIUSURA
S("CHIUSURA", "Numeri alla mano, il podio del vino resta europeo: Italia, Francia e Spagna. E l'Unione europea, da sola, fa circa il 61 per cento del vino del mondo.",
  map=(10, 30, 2.9), start=(12.5, 42.4, 4.4), fills=[F("italy", "blue", 0, 0.7), F("france", "red", 0.4, 0.5), F("spain", "red", 0.4, 0.5)],
  labels=[("T", "61 per cento", "UE ≈ 61% DEL VINO", "blue", (1500, 220), 70)])
S("CHIUSURA", "Ma per l'Unione europea il 2024, il 2025 e il 2026 sono le tre vendemmie più piccole di questo secolo. E nel mondo, dal 2020, le vigne si sono ridotte di quasi il 5 per cento.",
  foto=["chianti"], labels=[("T", "5 per cento", "VIGNETI DAL 2020: -4,8%", "orange", (1460, 220), 62)])
S("CHIUSURA", "E tu, quale vino della tua regione porteresti a tavola per far conoscere l'Italia? Scrivilo nei commenti. E se ti piace scoprire l'Italia e il mondo mappa per mappa, iscriviti al canale.",
  foto=["chiusura1", "chiusura2", "chiusura3", "chiusura4"])
S("CHIUSURA", "Ci vediamo alla prossima classifica.", map=(12.4, 42.2, 5.6), fills=[F("italy", "blue", 0, 0.5)], fine=True)

GEOMS = {"italy": {"country": "Italy"}, "france": {"country": "France", "bbox": [-6, 41, 10, 52]}, "spain": {"country": "Spain"}, "portugal": {"country": "Portugal"},
         "germany": {"country": "Germany"}, "romania": {"country": "Romania"}, "australia": {"country": "Australia"}, "chile": {"country": "Chile"}, "argentina": {"country": "Argentina"},
         "southafrica": {"country": "South Africa"}, "usa": {"country": "United States of America"}, "russia": {"country": "Russia"},
         "china": {"country": "China"}, "switzerland": {"country": "Switzerland"}, "austria": {"country": "Austria"},
         "slovenia": {"country": "Slovenia"}, "croatia": {"country": "Croatia"}}
TOP10 = ["lisbona", "berlino", "canberra", "santiago", "buenosaires", "capo", "washington", "madrid", "parigi", "roma"]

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
        sc = {"text": frase, "tts": tts(frase).replace("OIV", "o i vu").replace("Météo-France", "Meteo France").replace("ISTAT", "Istat").replace("Agenzia ICE", "Agenzia Ice").replace("l'ICE", "l'Ice")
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
            # primi piani (zoom >= 7.5): niente velo colorato leggero sul Paese (6/12 e 7/12: copriva tutta l'inquadratura)
            for f in [f for f in v.get("fills", []) if not (tgt[2] >= 7.5 and f.get("alpha", 0.5) <= 0.35)]:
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
          "fonti": "OIV World Wine Production Outlook, prime stime 2026 (18/11/2026); Fondazione Migrantes RIM 2026; Wikipedia", "geoms": geoms, "scenes": S_}
    json.dump(sb, open(os.path.join(QUI, "storyboard.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    # copione.md
    out, prev = ["# I 10 Paesi che producono più vino al mondo — copione\n"], None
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

