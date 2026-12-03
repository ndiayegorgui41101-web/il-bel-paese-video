#!/usr/bin/env python3
"""I 10 confini più corti del mondo (CIA World Factbook) -> storyboard.json + copione.md
Una scena = 1-2 frasi. Ogni scena è scritta qui con il suo visivo (mappa, stradale, antica, foto).
Lunghezze dei confini: CIA World Factbook (copia factbook.json su GitHub, aggiornata l'11/09/2026), confrontate con Wikipedia.
Coordinate: Wikipedia (it/en), 3/12/2026 (wiki/coords.json, en/*.txt).
Colori: Italia sempre blu; all'estero i due Paesi del confine in rosso e arancione.
Uso: python3 genera_storyboard.py [--elenco]"""
import json, os, re, sys, subprocess
QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, "..", "..", "sistema"))
from numeri_it import tts

# coordinate (lon, lat) da Wikipedia
P = {"prevlaka": (18.517778, 42.399167), "kotor": (18.67, 42.45),
     "ceuta": (-5.312, 35.888), "melilla": (-2.938628, 35.292045), "penon": (-4.299444, 35.172222),
     "ponte_amicizia": (130.641056, 42.415167), "chasan": (130.645556, 42.428333), "tumen": (130.696389, 42.294167),
     "umut": (44.803333, 39.655278), "nakhchivan": (45.5, 39.333333),
     "saintmartin": (-63.05, 18.06),
     "monaco": (7.42, 43.731111),
     "vaticano": (12.4525, 41.9025), "piazza": (12.456389, 41.902222),
     "hans": (-66.458333, 80.826389),
     "gib_confine": (-5.348363, 36.154933), "gib_aeroporto": (-5.349722, 36.151111), "gibilterra": (-5.35, 36.14),
     "kazungula": (25.2625, -17.791111),
     "sanmarino": (12.466667, 43.933333), "roma": (12.4964, 41.9028)}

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


# INTRO (fast pace)
S("INTRO", "Centocinquanta metri. Meno di due campi da calcio: è la lunghezza di un intero confine tra due Stati.",
  map=(25.2625, -17.791, 13.0), start=(20, 10, 2.4), fills=[F("botswana", "red", 1.2), F("zambia", "orange", 1.4)],
  labels=[("T", "Centocinquanta", "150 METRI", "red", (1500, 220), 96)], sfx=[["riser", 0.05, -8]], pins=["kazungula"])
S("INTRO", "Sulla cartina i confini sembrano tutti lunghi: linee che attraversano montagne, fiumi e deserti.",
  foto=["intro1", "intro2", "intro3", "intro4"])
S("INTRO", "Ma ce ne sono alcuni così corti che si vedono quasi per intero da un solo punto.",
  map=(12.4545, 41.9025, 15.2), street=True, pins=["piazza"])
S("INTRO", "Oggi vediamo i dieci confini più corti del mondo, dal decimo al primo, secondo i dati del CIA World Factbook.",
  map=(15, 25, 2.6), fills=[F("italy", "blue", 0.3, 0.55)],
  labels=[("T", "dieci", "TOP 10", "blue", (1560, 220), 110)], pins_all=True, sfx=[["boom", "dieci", -8]])
S("INTRO", "Uno di questi passa proprio da Roma. E un altro è cambiato quest'estate, dopo più di un secolo.",
  map=(12.5, 41.9, 6.0), fills=[F("italy", "blue", 0.2, 0.55)], icons=[("❓", "Roma", (12.4964, 41.9028), 110)],
  labels=[("T", "Roma", "ROMA?", "blue", (1500, 220), 80)])

# 10 CROAZIA - MONTENEGRO
S("10", "Al decimo posto c'è un confine che si affaccia sul nostro mare, dall'altra parte dell'Adriatico: quello tra Croazia e Montenegro.",
  map=(18.55, 42.52, 8.6), chapter=("Posizione 10", "Croazia – Montenegro"),
  fills=[F("italy", "blue", 0, 0.4), F("croatia", "red", 2.0), F("montenegro", "orange", quando_k("Montenegro"))],
  labels=[("L", "Croazia", "CROAZIA", (18.05, 42.70), -40, 50), ("L", "Montenegro", "MONTENEGRO", (19.0, 42.6), 40, 50)])
S("10", "Secondo il CIA World Factbook è lungo diciannove chilometri. Altre fonti arrivano a venticinque: la misura di un confine dipende sempre dalla scala della mappa.",
  map=(18.5, 42.5, 9.3), fills=[F("croatia", "red"), F("montenegro", "orange")],
  labels=[("T", "diciannove", "19 KM", "red", (1500, 220), 96), ("T", "venticinque", "ALTRE FONTI: 25 KM", "orange", (1500, 350), 54)],
  sfx=[["coin", "diciannove", -8]])
S("10", "Parte dalle montagne dove si incontrano Croazia, Montenegro e Bosnia ed Erzegovina, e scende fino all'ingresso delle Bocche di Cattaro.",
  map=(18.6, 42.45, 9.8), fills=[F("croatia", "red"), F("montenegro", "orange"), F("bosnia", "tan", quando_k("Bosnia"), 0.45)],
  labels=[("L", "Bosnia", "BOSNIA ED ERZEGOVINA", (18.35, 42.72), 0, 38), ("L", "Bocche", "BOCCHE DI CATTARO", "kotor", 50, 40)],
  pins=["kotor"])
S("10", "Le Bocche di Cattaro sono un insieme di baie profonde tra le montagne, sulla costa del Montenegro.", foto=["kotor"])
S("10", "Sulla punta della penisola di Prevlaka c'è capo Oštro, il punto più a sud della Croazia continentale.",
  map=(18.53, 42.405, 13.0), fills=[F("croatia", "red", 0, 0.35), F("montenegro", "orange", 0, 0.35)],
  labels=[("L", "Prevlaka", "PREVLAKA", "prevlaka", -60, 44), ("T", "punto più a sud", "PUNTO PIÙ A SUD", "red", (1500, 220), 60)], pins=["prevlaka"])
S("10", "Una volta questo confine non c'era nemmeno. Fino al 1947, tra Croazia e Montenegro c'era un piccolo pezzo di Bosnia: Sutorina.",
  vintage=(18.55, 42.48, 10.0, ["v_croatia", "v_montenegro", "v_bosnia"]), year="1947",
  labels=[("Lv", "Sutorina", "SUTORINA", (18.56, 42.47), 0, 50)])
S("10", "E dopo le guerre degli anni Novanta, la penisola di Prevlaka è stata sorvegliata da una missione delle Nazioni Unite fino al 2002.",
  foto=["prevlaka"])
S("10", "Ancora oggi il confine nelle acque delle Bocche non è stato fissato del tutto.",
  map=(18.56, 42.43, 11.5), fills=[F("croatia", "red", 0, 0.45), F("montenegro", "orange", 0, 0.45)],
  labels=[("T", "non è stato fissato", "CONFINE IN MARE: APERTO", "orange", (1460, 220), 56)])

# 9 SPAGNA - MAROCCO
S("10", "Oggi i valichi sono due. Il principale è a Debeli Brijeg, sulla strada europea E65; il secondo è stato aperto nel 1999.",
  map=(18.52, 42.48, 10.6), fills=[F("croatia", "red", 0, 0.4), F("montenegro", "orange", 0, 0.4)],
  labels=[("T", "due", "2 VALICHI", "red", (1500, 220), 80)])
S("9", "Spostandoci a ovest, nono posto: Spagna e Marocco. Sì, la Spagna confina con l'Africa.",
  map=(-4.2, 35.6, 7.2), chapter=("Posizione 9", "Spagna – Marocco"),
  fills=[F("spain", "red", 1.8), F("morocco", "orange", quando_k("Marocco"))],
  labels=[("L", "Spagna", "SPAGNA", (-4.4, 37.2), 0, 50), ("L", "Marocco", "MAROCCO", (-4.6, 34.6), 0, 50)])
S("9", "In tutto sono diciotto chilometri e mezzo di confine, divisi in tre pezzi.",
  map=(-4.1, 35.6, 7.6), fills=[F("spain", "red"), F("morocco", "orange")],
  labels=[("T", "diciotto", "18,5 KM", "red", (1500, 220), 96), ("T", "tre pezzi", "3 TRATTI", "orange", (1500, 350), 60)],
  pins=["ceuta", "melilla", "penon"], sfx=[["coin", "diciotto", -8]])
S("9", "Otto chilometri a Ceuta, proprio di fronte a Gibilterra. E dieci chilometri e mezzo a Melilla, più a est.",
  map=(-4.1, 35.55, 7.9), fills=[F("spain", "red"), F("morocco", "orange")],
  labels=[("L", "Ceuta", "CEUTA 8 KM", "ceuta", -60, 40, True), ("L", "Melilla", "MELILLA 10,5 KM", "melilla", -60, 40, True)],
  pins=["ceuta", "melilla"])
S("9", "Sono due città autonome spagnole sulla costa africana, che il Marocco rivendica.", foto=["ceuta", "melilla"])
S("9", "Ma il pezzo più curioso è il terzo. Si chiama Peñón de Vélez de la Gomera: una rocca spagnola di appena diciannovemila metri quadrati.",
  map=P["penon"] + (14.3,), start=(-4.29, 35.3, 9.0), fills=[F("spain", "red", 0, 0.4)],
  labels=[("L", "Peñón", "PEÑÓN DE VÉLEZ", "penon", -90, 44)], pins=["penon"])
S("9", "Era un'isola. Poi, negli anni Trenta, la sabbia del fiume e un terremoto l'hanno unita alla costa del Marocco.", foto=["penon"])
S("9", "Così è nato un confine di terra lungo appena settantacinque metri. Per Wikipedia è il tratto di confine più corto del mondo.",
  map=P["penon"] + (14.8,), labels=[("T", "settantacinque", "75 METRI", "red", (1500, 220), 96)], pins=["penon"], sfx=[["boom", "settantacinque", -8]])
S("9", "Sulla rocca non vivono civili: secondo Wikipedia, ci sono soltanto una sessantina di militari spagnoli.", foto=["penon2"])

# 8 COREA DEL NORD - RUSSIA
S("8", "Ottavo posto, e cambiamo continente. Siamo nell'estremo oriente russo, a centotrenta chilometri da Vladivostok.",
  map=(130.0, 42.8, 6.3), start=(100, 50, 3.2), chapter=("Posizione 8", "Corea del Nord – Russia"),
  fills=[F("russia", "orange", 1.8), F("nkorea", "red", 2.2), F("china", "tan", 2.4, 0.3)],
  labels=[("L", "Vladivostok", "RUSSIA", (132.0, 44.0), 0, 50), ("L", "oriente", "COREA DEL NORD", (127.8, 40.4), 0, 46), ("L", "oriente", "CINA", (127.5, 43.6), 0, 46)])
S("8", "Qui la Russia, il Paese più grande del mondo, ha il suo confine più corto: diciotto chilometri con la Corea del Nord.",
  map=(130.6, 42.4, 9.6), fills=[F("russia", "orange"), F("nkorea", "red"), F("china", "tan", 0, 0.3)],
  labels=[("T", "diciotto", "18 KM", "red", (1500, 220), 96)], sfx=[["coin", "diciotto", -8]])
S("8", "Il confine segue il fiume Tumen fino alla foce, nel mar del Giappone.",
  map=(130.68, 42.33, 11.0), fills=[F("russia", "orange", 0, 0.35), F("nkorea", "red", 0, 0.35)],
  labels=[("L", "Tumen", "FIUME TUMEN", "tumen", -60, 42)], pins=["tumen"])
S("8", "La storia di questo confine comincia nel 1860, quando la Cina cedette alla Russia le terre a est del fiume Ussuri.",
  vintage=(130.0, 44.0, 5.6, ["v_russia", "v_china", "v_nkorea"]), year="1860")
S("8", "Il passaggio principale è il ponte dell'Amicizia, del 1959: un ponte per i treni.",
  map=P["ponte_amicizia"] + (15.2,), labels=[("L", "Amicizia", "PONTE DELL'AMICIZIA", "ponte_amicizia", -70, 42)],
  pins=["ponte_amicizia"], icons=[("🚂", "treni", (130.6425, 42.4175), 70)])
S("8", "Il trattato principale sul confine è stato firmato nel 1985. E oltre ai diciotto chilometri di terra, ci sono circa ventidue chilometri di confine in mare.",
  map=(130.72, 42.3, 10.4), fills=[F("russia", "orange", 0, 0.4), F("nkorea", "red", 0, 0.4)],
  labels=[("T", "1985", "TRATTATO 1985", "orange", (1500, 220), 70), ("T", "ventidue", "+22 KM IN MARE", "red", (1500, 350), 60)])
S("8", "E sul lato russo c'è un solo centro abitato, Chasan: è l'unico comune della Russia al confine con la Corea del Nord.",
  foto=["tumen"])

# 7 TURCHIA - AZERBAIGIAN
S("7", "Settimo posto: diciassette chilometri tra la Turchia e l'Azerbaigian.",
  map=(45.0, 39.8, 6.4), start=(35, 40, 4.4), chapter=("Posizione 7", "Turchia – Azerbaigian"),
  fills=[F("turkey", "red", 1.6), F("azerbaijan", "orange", 2.0)],
  labels=[("T", "diciassette", "17 KM", "red", (1500, 350), 96)], sfx=[["coin", "diciassette", -8]])
S("7", "Eppure, sulla cartina, i due Paesi sembrano lontani. Il motivo è questo pezzo di terra: la Repubblica autonoma di Naxçıvan.",
  map=(45.4, 39.4, 7.3), fills=[F("turkey", "red"), F("azerbaijan", "orange"), F("armenia", "tan", 0.4, 0.35)],
  labels=[("L", "Naxçıvan", "NAXÇIVAN", "nakhchivan", 0, 50), ("L", "lontani", "ARMENIA", (44.9, 40.2), 0, 40)])
S("7", "È una parte dell'Azerbaigian staccata dal resto del Paese, chiusa tra Armenia, Iran e Turchia.",
  map=(45.6, 39.5, 6.9), fills=[F("turkey", "red"), F("azerbaijan", "orange"), F("armenia", "tan", 0, 0.35), F("iran", "yellow", quando_k("Iran"), 0.3)],
  labels=[("L", "Iran", "IRAN", (46.0, 38.6), 0, 44)])
S("7", "Secondo il censimento del 2019 qui vivono quasi quattrocentosessantamila persone. Il capoluogo porta lo stesso nome: Naxçıvan.", foto=["nakhchivan"],
  labels=[("T", "quattrocentosessantamila", "458.910 ABITANTI (2019)", "orange", (1460, 220), 56)])
S("7", "Il confine con la Turchia corre tutto lungo un fiume, l'Aras. E per entrambi i Paesi è il confine più corto.",
  map=P["umut"] + (11.5,), start=(45.0, 39.6, 9.0), fills=[F("turkey", "red", 0, 0.4), F("azerbaijan", "orange", 0, 0.4)],
  labels=[("L", "Aras", "FIUME ARAS", (44.83, 39.63), 60, 42)])
S("7", "Intorno è tutto pianura: ci sono solo campi, un'autostrada a quattro corsie e due posti di dogana.",
  map=P["umut"] + (13.2,), fills=[F("turkey", "red", 0, 0.3), F("azerbaijan", "orange", 0, 0.3)],
  icons=[("🚗", "autostrada", (44.80, 39.66), 70)], pins=["umut"])
S("7", "Per attraversarlo c'è un ponte del 1992. In turco si chiama Umut, che vuol dire speranza.",
  map=P["umut"] + (15.0,), labels=[("L", "Umut", "PONTE UMUT", "umut", -70, 44), ("T", "speranza", "UMUT = SPERANZA", "red", (1500, 220), 64)],
  pins=["umut"])
S("7", "E se un giorno la Turchia entrasse nell'Unione europea, l'Azerbaigian diventerebbe un Paese confinante con l'Unione.",
  map=(30.0, 44.0, 4.2), fills=[F("turkey", "red", 0.2), F("azerbaijan", "orange", 0.2), F("italy", "blue", 0.2, 0.5)],
  labels=[("T", "Unione europea", "UE?", "blue", (1500, 220), 96)])

# 6 SAINT-MARTIN
S("6", "Sesto posto. E adesso un confine europeo in mezzo ai Caraibi.",
  map=(-63.05, 18.06, 11.2), start=(-40, 30, 3.0), chapter=("Posizione 6", "Francia – Paesi Bassi"),
  fills=[F("stmartin", "red", 2.0, 0.5), F("sintmaarten", "orange", 2.2, 0.5)])
S("6", "Sull'isola di Saint-Martin si incontrano la Francia e i Paesi Bassi: sedici chilometri di confine.",
  map=(-63.06, 18.06, 11.6), fills=[F("stmartin", "red"), F("sintmaarten", "orange")],
  labels=[("L", "Francia", "FRANCIA", (-63.07, 18.09), 0, 46), ("L", "Paesi Bassi", "PAESI BASSI", (-63.06, 18.03), 0, 46),
          ("T", "sedici", "16 KM", "red", (1500, 220), 96)], sfx=[["coin", "sedici", -8]])
S("6", "L'isola è grande ottantasette chilometri quadrati ed è divisa dal 1648: il nord alla Francia, il sud agli olandesi.",
  vintage=(-63.05, 18.06, 12.0, ["v_stmartin", "v_sintmaarten"]), year="1648")
S("6", "Il trattato di quell'anno fu firmato in cima a un monte dell'isola, il monte Concordia.", foto=["marigot"])
S("6", "Prima l'isola era stata occupata dagli spagnoli, dal 1633. E ancora oggi solo la parte francese fa parte dell'Unione europea.",
  map=(-63.06, 18.06, 11.9), fills=[F("stmartin", "red", quando_k("parte francese"), 0.6), F("sintmaarten", "orange", 0, 0.35)],
  labels=[("T", "Unione europea", "SOLO IL LATO FRANCESE È UE", "red", (1460, 220), 52)])
S("6", "Eppure gli ultimi dettagli del confine sono stati sistemati solo nel 2023: più di tre secoli e mezzo dopo.",
  map=(-63.04, 18.07, 12.4), fills=[F("stmartin", "red", 0, 0.45), F("sintmaarten", "orange", 0, 0.45)],
  labels=[("T", "2023", "2023", "orange", (1500, 220), 96)], sfx=[["ding", "2023", -8]])
S("6", "La parte francese è più grande, ma quella olandese è più abitata: nel 2019, quarantunomila abitanti contro trentaduemila.",
  foto=["philipsburg"], labels=[("T", "quarantunomila", "LATO OLANDESE 41.177", "orange", (1460, 220), 56), ("T", "trentaduemila", "LATO FRANCESE 32.489", "red", (1460, 340), 56)])

# 5 FRANCIA - MONACO
S("5", "Ed eccoci al quinto posto, a pochi chilometri dall'Italia: il Principato di Monaco.",
  map=(7.5, 43.8, 9.6), start=(10, 44, 6.0), chapter=("Posizione 5", "Francia – Monaco"),
  fills=[F("italy", "blue", 0.5, 0.5), F("france", "red", 1.4, 0.45)],
  labels=[("L", "Monaco", "MONACO", "monaco", 60, 48)], pins=["monaco"])
S("5", "Per il CIA World Factbook, il confine tra Monaco e la Francia è lungo sei chilometri. Altre misure scendono a quattro e mezzo.",
  map=(7.42, 43.735, 13.6), street=True, pins=["monaco"],
  labels=[("T", "sei chilometri", "6 KM", "red", (1500, 220), 96), ("T", "quattro e mezzo", "ALTRE MISURE: 4,4 KM", "orange", (1500, 350), 54)],
  sfx=[["coin", "sei chilometri", -8]])
S("5", "Il Principato è tutto qui: due chilometri quadrati. È il secondo Stato più piccolo del mondo.", foto=["monaco"],
  labels=[("T", "due chilometri", "2,08 KM²", "red", (1500, 220), 80)])
S("5", "Da una parte c'è il mare. Per il resto è circondato dalla Francia, e Ventimiglia è a quattordici chilometri.",
  map=(7.48, 43.76, 11.4), fills=[F("italy", "blue", 0, 0.5), F("france", "red", 0, 0.4)],
  labels=[("L", "Ventimiglia", "ITALIA", (7.56, 43.83), 0, 50), ("L", "Francia", "FRANCIA", (7.33, 43.78), 0, 50)])
S("5", "Una volta il Principato era più grande: comprendeva anche Mentone e Roccabruna, che nel 1848 si dichiararono città libere.",
  foto=["monacoporto"])

# 4 ITALIA - VATICANO
S("4", "Quarto posto. E questa volta il confine è nostro.",
  map=(12.45, 41.9, 10.5), start=(12.5, 42.0, 5.8), chapter=("Posizione 4", "Italia – Vaticano"),
  fills=[F("italy", "blue", 0.2, 0.5)], pins=["vaticano"])
S("4", "Tre chilometri e quattrocento metri: tanto è lungo, per il CIA World Factbook, il confine tra l'Italia e la Città del Vaticano.",
  map=(12.4525, 41.9035, 15.3), street=True,
  labels=[("T", "Tre chilometri", "3,4 KM", "blue", (1500, 220), 96), ("L", "Città del Vaticano", "CITTÀ DEL VATICANO", "vaticano", -80, 44)],
  sfx=[["coin", "Tre chilometri", -8]])
S("4", "Wikipedia indica tre chilometri e duecento metri. In ogni caso, è il confine di uno Stato di quarantaquattro ettari: il più piccolo del mondo.",
  map=(12.4525, 41.9025, 15.8), street=True,
  labels=[("T", "quarantaquattro", "0,44 KM²", "blue", (1500, 220), 90), ("T", "più piccolo", "IL PIÙ PICCOLO DEL MONDO", "blue", (1500, 350), 50)])
S("4", "A nord, a ovest e a sud il confine segue le mura vaticane. Ma davanti alla basilica attraversa piazza San Pietro.", foto=["cupola"])
S("4", "Qui a separare i due Stati c'è soltanto una linea bianca sul selciato, dove la piazza incontra piazza Pio dodicesimo.",
  map=P["piazza"] + (17.6,), street=True, labels=[("L", "linea bianca", "LINEA BIANCA", (12.4583, 41.9022), -60, 44, True)],
  pins=[(12.4583, 41.9022)])
S("4", "E secondo i Patti Lateranensi, la piazza è vaticana, ma di norma a sorvegliarla è la polizia italiana.", foto=["vaticano"])
S("4", "Lo Stato è nato nel 1929, con i Patti firmati l'undici febbraio tra il Regno d'Italia e la Santa Sede.",
  vintage=(12.3, 41.9, 9.0, ["v_italy"]), year="1929", labels=[("Lv", "Santa Sede", "CITTÀ DEL VATICANO", "vaticano", -60, 44)])

# 3 CANADA - DANIMARCA
S("3", "Terzo posto. Dal centro di Roma ci spostiamo nell'Artico, a più di ottanta gradi di latitudine nord.",
  map=(-66.5, 80.6, 6.0), start=(-40, 60, 2.8), chapter=("Posizione 3", "Canada – Danimarca"),
  fills=[F("canada", "red", 1.6, 0.45), F("greenland", "orange", 1.9, 0.45)],
  labels=[("L", "Artico", "CANADA", (-75.0, 80.0), 0, 48), ("L", "Artico", "GROENLANDIA", (-58.0, 81.0), 0, 48)])
S("3", "Qui c'è l'isola di Hans: uno scoglio di calcare di poco più di un chilometro quadrato, senza abitanti.",
  map=P["hans"] + (12.6,), start=(-66.5, 80.7, 8.0), labels=[("L", "Hans", "ISOLA DI HANS", "hans", -80, 46)], pins=["hans"])
S("3", "Si trova nello stretto tra il Canada e la Groenlandia, che fa parte del Regno di Danimarca.", foto=["hans"])
S("3", "In questo punto lo stretto è largo circa trentacinque chilometri, e l'isola è proprio nel mezzo: nelle acque di tutti e due i Paesi.",
  map=(-66.3, 80.8, 9.6), fills=[F("canada", "red", 0, 0.4), F("greenland", "orange", 0, 0.4)],
  labels=[("T", "trentacinque", "35 KM", "orange", (1500, 220), 90)], pins=["hans"])
S("3", "Per decenni l'isola è stata contesa. Nel 1984 un ministro danese piantò la bandiera e lasciò una bottiglia di liquore.",
  map=P["hans"] + (13.4,), icons=[("🇩🇰", "bandiera", (-66.452, 80.828), 90), ("🍾", "bottiglia", (-66.465, 80.825), 80)],
  labels=[("T", "1984", "1984", "orange", (1500, 220), 96)])
S("3", "I canadesi risposero con la loro bandiera e una bottiglia di whisky canadese. La chiamarono la guerra del whisky.",
  map=P["hans"] + (13.2,), icons=[("🇨🇦", "bandiera", (-66.468, 80.827), 90), ("🥃", "whisky", (-66.448, 80.826), 80)],
  labels=[("T", "guerra del whisky", "LA GUERRA DEL WHISKY", "red", (1460, 220), 64)])
S("3", "Poi, il quattordici giugno 2022, l'accordo: l'isola divisa più o meno a metà.",
  map=P["hans"] + (13.0,), icons=[("🇨🇦", "accordo", (-66.468, 80.8265), 90), ("🇩🇰", "accordo", (-66.449, 80.8262), 90)],
  labels=[("T", "2022", "14 GIUGNO 2022", "orange", (1500, 220), 70), ("T", "metà", "DIVISA A METÀ", "red", (1500, 350), 60)], sfx=[["ding", "2022", -8]])
S("3", "Così il Canada e la Danimarca hanno ottenuto un confine di terra: un chilometro e trecento metri.",
  map=P["hans"] + (13.8,), labels=[("T", "un chilometro", "1,3 KM", "red", (1500, 220), 96)], sfx=[["coin", "un chilometro", -8]])

# 2 GIBILTERRA
S("2", "Secondo posto: Gibilterra. Un chilometro e duecento metri tra la Spagna e il Regno Unito.",
  map=(-5.35, 36.145, 12.6), start=(-4.5, 37.5, 6.0), chapter=("Posizione 2", "Spagna – Regno Unito"),
  fills=[F("spain", "red", 1.6, 0.45), F("gibraltar", "orange", 2.0, 0.55)],
  labels=[("T", "Un chilometro", "1,2 KM", "red", (1500, 350), 96)], sfx=[["coin", "Un chilometro", -8]])
S("2", "Gibilterra è britannica dal 1713, dal trattato di Utrecht.", foto=["gibilterra"])
S("2", "Il confine attraversa l'istmo che unisce la Rocca alla Spagna, davanti alla città di La Línea de la Concepción.",
  map=P["gib_confine"] + (14.6,), street=True,
  labels=[("L", "La Línea", "LA LÍNEA", (-5.347, 36.162), -30, 42), ("L", "Rocca", "GIBILTERRA", (-5.352, 36.142), 0, 42)], pins=["gib_confine"])
S("2", "E qui la strada principale verso la Spagna taglia la pista dell'aeroporto. Dal 2023 c'è un tunnel, e il traffico non si ferma più a ogni volo.",
  foto=["gibaeroporto"])
S("2", "Ma la vera novità è di quest'estate. Il quindici luglio 2026, a mezzanotte, i controlli di frontiera sono stati tolti.",
  map=P["gib_confine"] + (16.0,), street=True, labels=[("T", "quindici luglio", "15 LUGLIO 2026", "orange", (1500, 220), 80)],
  sfx=[["boom", "quindici luglio", -8]])
S("2", "Insieme ai controlli è stata tolta anche la recinzione, che c'era dal 1909. Oggi Gibilterra è trattata come parte dell'area Schengen.",
  foto=["gibconfine"], labels=[("T", "1909", "RECINZIONE DAL 1909", "red", (1460, 220), 60)])

# 1 BOTSWANA - ZAMBIA
S("1", "E arriviamo al primo posto. Siamo in Africa, sul fiume Zambesi.",
  map=(25.0, -18.5, 5.6), start=(20, 5, 3.0), chapter=("Posizione 1", "Botswana – Zambia"),
  fills=[F("botswana", "red", 1.6), F("zambia", "orange", 1.9)],
  labels=[("L", "Africa", "ZAMBIA", (27.5, -14.5), 0, 50), ("L", "Africa", "BOTSWANA", (24.0, -22.0), 0, 50)])
S("1", "Qui il Botswana e lo Zambia si toccano per appena centocinquanta metri.",
  map=P["kazungula"] + (14.2,), start=(25.25, -17.8, 10.0), fills=[F("botswana", "red", 0, 0.35), F("zambia", "orange", 0, 0.35)],
  labels=[("T", "centocinquanta", "150 METRI", "red", (1500, 220), 110)], sfx=[["boom", "centocinquanta", -6]])
S("1", "E a poco più di un chilometro ci sono anche i confini della Namibia e dello Zimbabwe: quattro Paesi quasi nello stesso punto.",
  map=(25.27, -17.80, 12.2), fills=[F("botswana", "red", 0, 0.4), F("zambia", "orange", 0, 0.4), F("namibia", "yellow", quando_k("Namibia"), 0.4), F("zimbabwe", "tan", quando_k("Zimbabwe"), 0.45)],
  labels=[("L", "Namibia", "NAMIBIA", (25.215, -17.775), 0, 40), ("L", "Zimbabwe", "ZIMBABWE", (25.315, -17.835), 0, 40),
          ("L", "quattro", "ZAMBIA", (25.31, -17.76), 0, 40), ("L", "quattro", "BOTSWANA", (25.225, -17.835), 0, 40)])
S("1", "Per anni, l'unico modo per passare direttamente da un Paese all'altro era il traghetto di Kazungula.", foto=["zambesi"])
S("1", "Poi, nel maggio 2021, ha aperto un ponte stradale e ferroviario lungo novecentoventitré metri.",
  map=P["kazungula"] + (15.0,), labels=[("T", "novecentoventitré", "PONTE: 923 METRI", "orange", (1500, 220), 70)],
  icons=[("🌉", "ponte", (25.2625, -17.7911), 90)])
S("1", "Lo ha costruito un'impresa sudcoreana, e ci sono voluti sette anni di lavori.", foto=["kazungula2"])
S("1", "Ed è un ponte curvo: per usare quei centocinquanta metri di confine, gira intorno ai confini dello Zimbabwe e della Namibia.",
  foto=["kazungula"])
S("1", "Centocinquanta metri di confine, e quasi un chilometro di ponte per usarli.",
  map=P["kazungula"] + (14.6,), fills=[F("botswana", "red", 0, 0.35), F("zambia", "orange", 0, 0.35)],
  labels=[("T", "Centocinquanta", "150 M", "red", (1500, 220), 96), ("T", "quasi un chilometro", "923 M", "orange", (1500, 350), 96)])

# CHIUSURA
S("CHIUSURA", "E l'Italia? Oltre al Vaticano, c'è San Marino: trentasette chilometri di confine, poco fuori dalla nostra classifica.",
  map=(12.45, 43.93, 9.6), start=(12.5, 42.5, 6.0), fills=[F("italy", "blue", 0, 0.5), F("sanmarino", "red", 1.0, 0.6)],
  labels=[("L", "San Marino", "SAN MARINO", "sanmarino", -70, 46), ("T", "trentasette", "37 KM", "red", (1500, 220), 96)], pins=["sanmarino"])
S("CHIUSURA", "E tu, quale di questi confini ti piacerebbe attraversare a piedi? Scrivilo nei commenti. E se ti piace scoprire il mondo mappa per mappa, iscriviti al canale.",
  foto=["chiusura1", "chiusura2", "chiusura3", "chiusura4"])
S("CHIUSURA", "Ci vediamo alla prossima classifica.", map=(12.4, 42.2, 5.6), fills=[F("italy", "blue", 0, 0.5)], fine=True)


GEOMS = {"italy": "Italy", "croatia": "Croatia", "montenegro": "Montenegro", "bosnia": "Bosnia and Herzegovina", "spain": "Spain",
         "morocco": "Morocco", "russia": "Russia", "nkorea": "North Korea", "china": "China", "turkey": "Turkey", "azerbaijan": "Azerbaijan",
         "armenia": "Armenia", "iran": "Iran", "stmartin": "Saint Martin", "sintmaarten": "Sint Maarten", "france": "France",
         "canada": "Canada", "greenland": "Greenland", "gibraltar": "Gibraltar", "botswana": "Botswana", "zambia": "Zambia",
         "namibia": "Namibia", "zimbabwe": "Zimbabwe", "sanmarino": "San Marino"}
TOP10 = ["prevlaka", "penon", "ponte_amicizia", "umut", "saintmartin", "monaco", "vaticano", "hans", "gib_confine", "kazungula"]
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
        sc = {"text": frase, "tts": tts(frase).replace("CIA", "Cia").replace("Naxçıvan", "Nakicevan").replace("Oštro", "Ostro")
              .replace("Chasan", "Kasan").replace("Peñón de Vélez de la Gomera", "Pegnón de Vélez de la Gòmera")}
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
            for f in v.get("fills", []):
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
        geoms[g] = {"country": GEOMS[g[2:] if g.startswith("v_") else g]}
    sb = {"format": "16:9", "crf": 21, "maxrate": "4500k", "gap": 0.05, "tail": 1.2, "crossfade": 0.4,
          "fonti": "CIA World Factbook (lunghezze dei confini); Wikipedia", "geoms": geoms, "scenes": S_}
    json.dump(sb, open(os.path.join(QUI, "storyboard.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    # copione.md
    out, prev = ["# I 10 confini più corti del mondo — copione\n"], None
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
