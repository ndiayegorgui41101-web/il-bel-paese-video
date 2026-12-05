#!/usr/bin/env python3
"""Le 10 regioni italiane con più siti Unesco (5/12/2026) -> storyboard.json + copione.md
Fonti: lista Unesco del patrimonio mondiale (whc.unesco.org) tramite Wikipedia it "Patrimoni dell'umanità d'Italia" (tabella per regione, 62 siti al 2026);
AGI 26/07/2026 (teatri condominiali, 62 siti); Farnesina, comunicato luglio 2026 (primato mondiale); greenMe 02/08/2026 (siti per regione, controllo del podio).
Conteggio: siti propri + condivisi; a parità passa avanti chi ha più siti propri; Emilia-Romagna e Campania pari merito (5° posto).
Uso: python3 genera_storyboard.py [--elenco]"""
import json, os, re, sys, subprocess
QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, "..", "..", "sistema"))
from numeri_it import tts

# coordinate (lon, lat) da Wikipedia it (wiki/coords.json, 5/12/2026); centri delle regioni = punto interno del poligono ISTAT
P = {"aquileia": (13.366667, 45.766667), "palmanova": (13.316944, 45.9), "cividale": (13.435, 46.0905), "trecime": (12.3055, 46.6186),
     "casteldelmonte": (16.270935, 41.084754), "alberobello": (17.237461, 40.784061), "montesantangelo": (15.966667, 41.7),
     "torino": (7.676111, 45.079167), "ivrea": (7.874797, 45.467379), "alba": (8.025636, 44.691542), "roma": (12.482778, 41.893056),
     "tivoli": (12.8, 41.966667), "cerveteri": (12.105, 42.0075), "tarquinia": (11.756111, 42.249167), "brindisi": (17.945833, 40.638333),
     "ravenna": (12.201667, 44.416111), "modena": (10.92572, 44.64582), "bologna": (11.342778, 44.493889), "ferrara": (11.6175, 44.839167),
     "napoli": (14.248611, 40.835833), "pompei": (14.49, 40.7511), "caserta": (14.333333, 41.066667), "amalfi": (14.602778, 40.633333),
     "benevento": (14.783333, 41.133333), "agrigento": (13.57465, 37.312299), "noto": (15.083333, 36.883333), "siracusa": (15.2875, 37.069167),
     "etna": (14.99322, 37.750835), "palermo": (13.361262, 38.115658), "casale": (14.334, 37.366), "firenze": (11.254167, 43.771389),
     "pisa": (10.4, 43.716667), "montecatini": (10.771111, 43.882778), "venezia": (12.331944, 45.439722), "verona": (10.992778, 45.438611),
     "padova": (11.873333, 45.407778), "capodiponte": (10.346111, 46.031667), "milano": (9.19, 45.466944), "mantova": (10.791111, 45.156389),
     "sabbioneta": (10.489722, 44.999167), "tirano": (10.168889, 46.216389), "bergamo": (9.67, 45.695), "urbino": (12.6372, 43.725239),
     "aosta": (7.320556, 45.737222), "campobasso": (14.6684, 41.561),
     "toscanac": (11.21, 43.42), "siciliac": (14.14, 37.47), "lombardiac": (9.68, 45.66), "venetoc": (12.1, 45.74)}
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
    if key not in FOTO:
        return {"photo": f"MANCA/{key}", "motion": motion}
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


IT = F("italy", "blue", 0, 0.35)


def R(reg, at=1.8, col="red", alpha=0.6):
    return F(reg, col, at, alpha)


def gia(*regs):
    return [F(r, "tan", 0, 0.45) for r in regs]


# ESPERIMENTO 05/12: quantità di foto — circa una scena su due è una foto vera (di base una ogni 3-5 scene)
# INTRO (fast pace, circa 40 s)
S("INTRO", "Sessantadue. Tanti sono i luoghi italiani iscritti nella lista del patrimonio mondiale dell'Unesco.",
  map=(12.5, 42.4, 5.7), start=(20, 30, 2.4), fills=[F("italy", "blue", 0.8, 0.6)],
  labels=[("T", "Sessantadue", "62 SITI UNESCO", "blue", (1500, 220), 96)], sfx=[["riser", 0.05, -8], ["boom", "Sessantadue", -8]])
S("INTRO", "Secondo il Ministero degli Esteri, nessun Paese al mondo ne ha di più.",
  foto=["roma", "venezia", "firenze", "dolomiti"], labels=[("T", "nessun Paese", "PRIMATO MONDIALE", "blue", (1460, 220), 64)])
S("INTRO", "L'ultimo è arrivato a luglio del 2026: dieci teatri storici tra Marche, Emilia-Romagna e Umbria.",
  foto=["teatri", "teatri2"], labels=[("T", "2026", "LUGLIO 2026", "blue", (1500, 220), 70)])
S("INTRO", "Ma come sono distribuiti, da Nord a Sud? Ci sono regioni che ne contano dieci, e due regioni che non ne hanno nemmeno uno.",
  map=(12.4, 42.3, 5.9), fills=[F("italy", "blue", 0, 0.45)],
  icons=[("❓", "dieci", (9.7, 45.7), 80), ("❓", "nemmeno", (7.4, 45.7), 64), ("❓", "nemmeno", (14.6, 41.7), 64)], sfx=[["ding", "nemmeno", -8]])
S("INTRO", "Oggi vediamo le dieci regioni con più siti Unesco, dalla decima alla prima.",
  foto=["pisa2", "agrigento2", "alberobello2", "cenacolo"], labels=[("T", "dieci", "TOP 10", "blue", (1560, 220), 110)], sfx=[["boom", "dieci", -8]])
S("INTRO", "Contiamo anche i siti condivisi tra più regioni, come le Dolomiti. E a parità di numero, passa avanti chi ne ha di più tutti suoi.",
  map=(11.9, 46.3, 7.3), start=(12.4, 42.3, 5.9), fills=[IT, F("trentino", "orange", "Dolomiti", 0.5), F("veneto", "orange", "Dolomiti", 0.5), F("friuli", "orange", "Dolomiti", 0.5)],
  icons=[("🏔️", "Dolomiti", (12.3055, 46.6186), 90)], labels=[("L", "Dolomiti", "DOLOMITI", "trecime", -70, 46)])

# 10 FRIULI-VENEZIA GIULIA
S("10", "Decimo posto: il Friuli-Venezia Giulia, con cinque siti Unesco.",
  map=(13.1, 46.1, 7.8), start=(12.4, 43.5, 5.6), chapter=("Posizione 10", "Friuli-Venezia Giulia"), fills=[IT, R("friuli")],
  labels=[("T", "cinque", "5 SITI", "red", (1560, 350), 96)], sfx=[["ding", "cinque", -8]])
S("10", "Uno solo è tutto suo: Aquileia, nella lista dal 1998.",
  map=(13.367, 45.767, 12.0), start=(13.1, 46.0, 8.6), street=True, labels=[("L", "Aquileia", "AQUILEIA", "aquileia", -60, 46), ("T", "1998", "DAL 1998", "red", (1540, 220), 76)],
  pins=["aquileia"])
S("10", "Secondo l'Unesco era una delle città più grandi e ricche dell'Impero romano, finché Attila non la distrusse, a metà del quinto secolo.",
  foto=["aquileia"])
S("10", "Della sua basilica, l'Unesco ricorda soprattutto il grande pavimento a mosaico.", foto=["aquileia2"])
S("10", "Gli altri quattro siti li divide con altre regioni. Poco più in alto c'è Cividale del Friuli, uno dei luoghi del potere dei Longobardi.",
  map=(13.43, 46.09, 11.0), start=(13.2, 45.9, 8.6), street=True, labels=[("L", "Cividale", "CIVIDALE DEL FRIULI", "cividale", -60, 44)], pins=["cividale"])
S("10", "Spostandoci verso la pianura, ecco Palmanova, la città fortezza a forma di stella: è tra le opere di difesa veneziane.", foto=["palmanova"])
S("10", "E poi le antiche palafitte attorno alle Alpi, e le Dolomiti, nella lista dal 2009, che il Friuli divide con Veneto e Trentino-Alto Adige.",
  map=(12.9, 46.3, 7.9), fills=[IT, R("friuli", 0, alpha=0.4)], icons=[("🏔️", "Dolomiti", (12.6, 46.45), 90), ("🛖", "palafitte", (12.55, 45.98), 70)])

# 9 PUGLIA
S("9", "Nono posto: la Puglia, anche lei con cinque siti, ma due tutti suoi.",
  map=(16.6, 41.0, 7.3), start=(13.1, 46.1, 5.6), chapter=("Posizione 9", "Puglia"), fills=[IT, *gia("friuli"), R("puglia")],
  labels=[("T", "cinque", "5 SITI", "red", (1560, 350), 96)], sfx=[["ding", "cinque", -8]])
S("9", "Il primo è Castel del Monte, nella lista dal 1996. Lo costruì l'imperatore Federico Secondo, nel Duecento.",
  map=(16.271, 41.085, 12.0), start=(16.4, 41.0, 8.4), labels=[("L", "Castel", "CASTEL DEL MONTE", "casteldelmonte", -60, 44), ("T", "1996", "DAL 1996", "red", (1540, 220), 76)],
  pins=["casteldelmonte"], icons=[("🏰", "costruì", (16.33, 41.06), 70)])
S("9", "Ha una pianta ottagonale, studiata con precisione matematica, e mescola l'arte classica, l'Oriente islamico e il gotico dei cistercensi.", foto=["casteldelmonte"])
S("9", "Lo stesso anno entrano nella lista i trulli di Alberobello: case di pietra calcarea costruite a secco, cioè senza malta.",
  foto=["alberobello"])
S("9", "Poi tre siti condivisi: il santuario di San Michele a Monte Sant'Angelo, dei Longobardi, e le faggete secolari della Foresta Umbra, sul Gargano.",
  foto=["montesantangelo"])
S("9", "E la Via Appia, nella lista dal 2024: da Roma arriva fino a Brindisi.",
  map=(15.2, 41.3, 6.7), start=(16.6, 41.0, 7.3), fills=[IT, R("puglia", 0, alpha=0.4)],
  routes=[("appia", "Roma", [[12.48, 41.89], [13.25, 41.28], [14.33, 41.08], [14.78, 41.13], [15.8, 40.97], [16.6, 40.66], [17.95, 40.64]])],
  labels=[("L", "Brindisi", "BRINDISI", "brindisi", -55, 40), ("T", "2024", "VIA APPIA 2024", "red", (1500, 220), 70)], pins=["roma", "brindisi"])

# 8 PIEMONTE
S("8", "Ottavo posto, e saliamo a Nord-Ovest: il Piemonte, cinque siti e tre tutti suoi.",
  map=(8.0, 45.0, 7.4), start=(16.6, 41.0, 5.6), chapter=("Posizione 8", "Piemonte"), fills=[IT, *gia("friuli", "puglia"), R("piemonte")],
  labels=[("T", "cinque", "5 SITI", "red", (1560, 350), 96)], sfx=[["ding", "cinque", -8]])
S("8", "Il primo sono le residenze dei Savoia, nella lista dal 1997. Tutto comincia nel 1562, quando il duca Emanuele Filiberto porta la capitale a Torino.",
  vintage=(7.68, 45.07, 8.2, ["v_italy", "v_france", "v_switzerland"]), year="1562",
  labels=[("Lv", "Torino", "TORINO", "torino", -60, 56)], icons=[("👑", "capitale", (7.68, 45.07), 80)])
S("8", "Da lì nasce una corona di palazzi, dal Palazzo Reale fino alle residenze fuori città, come la Venaria.",
  foto=["torino", "venaria"])
S("8", "Poi le colline del vino: Langhe-Roero e Monferrato, dal 2014.", foto=["langhe"])
S("8", "E nel 2018 un sito del Novecento: Ivrea, la città industriale cresciuta grazie all'Olivetti.",
  map=(7.875, 45.467, 12.0), start=(7.8, 45.2, 8.4), street=True, labels=[("L", "Ivrea", "IVREA", "ivrea", -60, 46), ("T", "2018", "DAL 2018", "red", (1540, 220), 76)],
  pins=["ivrea"])
S("8", "Gli ultimi due li divide con altre regioni: i Sacri Monti, sette su nove in Piemonte, e le palafitte preistoriche.",
  map=(8.6, 45.5, 7.4), fills=[IT, R("piemonte", 0, alpha=0.5), F("lombardia", "orange", "Sacri", 0.45)],
  icons=[("⛪", "Sacri", (8.2, 45.8), 80), ("🛖", "palafitte", (8.6, 45.3), 70)])

# 7 LAZIO
S("7", "Settimo posto: il Lazio, con sei siti.",
  map=(12.6, 41.95, 7.6), start=(8.0, 45.0, 5.6), chapter=("Posizione 7", "Lazio"), fills=[IT, *gia("friuli", "puglia", "piemonte"), R("lazio")],
  labels=[("T", "sei", "6 SITI", "red", (1560, 350), 96)], sfx=[["ding", "sei", -8]])
S("7", "Il più antico è il centro storico di Roma, nella lista dal 1980. È un sito che il Lazio divide con un altro Stato: la Santa Sede.",
  map=(12.48, 41.895, 12.6), start=(12.5, 41.9, 9.0), street=True,
  labels=[("L", "Roma", "ROMA", "roma", -60, 50), ("T", "1980", "DAL 1980", "red", (1540, 220), 76)], pins=["roma"])
S("7", "Dentro ci sono i Fori, il Pantheon, il Mausoleo di Augusto e la Colonna Traiana.", foto=["roma2"])
S("7", "Spostandoci a est, una sola città ne ha due: Tivoli, con Villa Adriana e Villa d'Este.",
  map=(12.8, 41.96, 11.4), start=(12.55, 41.9, 9.4), street=True, labels=[("L", "Tivoli", "TIVOLI", "tivoli", -60, 46), ("T", "due", "2 SITI IN UNA CITTÀ", "red", (1480, 220), 64)],
  pins=["tivoli"])
S("7", "Villa Adriana la fece costruire l'imperatore Adriano nel secondo secolo, mescolando architetture di Egitto, Grecia e Roma.", foto=["villaadriana"])
S("7", "Villa d'Este, con le sue fontane, è uno dei grandi giardini italiani del Cinquecento.", foto=["villadeste"])
S("7", "A nord di Roma ci sono le necropoli etrusche di Cerveteri e Tarquinia, nella lista dal 2004. Alcune tombe sono scavate nella roccia e coperte da grandi tumuli.", foto=["cerveteri"],
  labels=[("T", "2004", "DAL 2004", "red", (1540, 220), 76)])
S("7", "E poi la Via Appia, e le faggete antiche del Monte Cimino e del Monte Raschio.",
  map=(12.3, 42.0, 8.2), fills=[IT, R("lazio", 0, alpha=0.45)], icons=[("🌳", "Cimino", (12.2, 42.4), 70), ("🌳", "Raschio", (12.1, 42.2), 70)],
  routes=[("appia2", "Appia", [[12.48, 41.89], [12.62, 41.75], [12.95, 41.47], [13.25, 41.28]])])

# 5 EMILIA-ROMAGNA (pari merito)
S("5a", "E ora un pari merito. Quinto posto per due regioni con gli stessi numeri: sette siti, cinque tutti loro. La prima è l'Emilia-Romagna.",
  map=(11.2, 44.5, 7.5), start=(12.6, 41.95, 5.6), chapter=("Posizione 5", "Emilia-Romagna"), fills=[IT, *gia("friuli", "puglia", "piemonte", "lazio"), R("emilia", "Emilia")],
  labels=[("T", "sette", "7 SITI", "red", (1560, 350), 96)], sfx=[["ding", "sette", -8]])
S("5a", "A Ravenna, che nel quinto secolo fu capitale dell'Impero romano, ci sono otto monumenti con mosaici unici.", foto=["ravenna"])
S("5a", "A Modena c'è il Duomo romanico del dodicesimo secolo, opera di Lanfranco e Wiligelmo; a Ferrara, la città del Rinascimento con il suo delta del Po.",
  map=(11.3, 44.75, 8.4), fills=[IT, R("emilia", 0, alpha=0.45)], labels=[("L", "Modena", "MODENA", "modena", -55, 42), ("L", "Ferrara", "FERRARA", "ferrara", -55, 42)],
  pins=["modena", "ferrara"])
S("5a", "Nel 2021 sono arrivati i portici di Bologna: in città ne contano sessantadue chilometri.", foto=["bologna"],
  labels=[("T", "sessantadue", "62 KM DI PORTICI", "red", (1500, 220), 70)])
S("5a", "E nel 2023 un sito sotto terra: le grotte nei gessi dell'Appennino, oltre novecento in una zona piccola.",
  map=(11.5, 44.35, 8.6), fills=[IT, R("emilia", 0, alpha=0.45)], labels=[("T", "novecento", "OLTRE 900 GROTTE", "red", (1500, 220), 70)],
  icons=[("⛰️", "grotte", (11.45, 44.38), 80)])
S("5a", "Più due siti condivisi: le foreste di faggi di Sasso Fratino, e uno dei dieci teatri storici del 2026.", foto=["ferrara"])

# 5 CAMPANIA (pari merito)
S("5b", "Stessi numeri per la Campania: sette siti, cinque tutti suoi.",
  map=(14.9, 40.8, 7.6), start=(11.2, 44.5, 5.6), chapter=("Posizione 5", "Campania"), fills=[IT, *gia("friuli", "puglia", "piemonte", "lazio", "emilia"), R("campania", 1.4)],
  labels=[("T", "sette", "7 SITI", "red", (1560, 350), 96)], sfx=[["ding", "sette", -8]])
S("5b", "Il primo, nel 1995, è il centro storico di Napoli, nata come Neapolis greca nel 470 avanti Cristo.", foto=["napoli"],
  labels=[("T", "1995", "DAL 1995", "red", (1540, 220), 76)])
S("5b", "Due anni dopo, nel 1997, la Campania ne ottiene tre insieme: Pompei ed Ercolano, la Reggia di Caserta e la Costiera Amalfitana.",
  foto=["pompei", "caserta", "amalfi"], labels=[("T", "tre", "3 SITI NEL 1997", "red", (1500, 220), 70)])
S("5b", "Pompei ed Ercolano furono sepolte dall'eruzione del Vesuvio, nel 79 dopo Cristo.",
  map=(14.49, 40.751, 12.0), start=(14.4, 40.8, 9.2), labels=[("L", "Pompei", "POMPEI", "pompei", -60, 46)], pins=["pompei"], icons=[("🌋", "Vesuvio", (14.426, 40.821), 90)])
S("5b", "La Reggia di Caserta la volle il re Carlo di Borbone a metà del Settecento: doveva rivaleggiare con Versailles. Oltre al palazzo ci sono il parco, i boschi e perfino una manifattura della seta.", foto=["caserta2"])
S("5b", "Nel 1998 arriva il Cilento, con Paestum e Velia.", foto=["paestum"])
S("5b", "E poi due siti condivisi: Santa Sofia a Benevento, dei Longobardi, e la Via Appia.",
  map=(14.78, 41.13, 9.4), start=(14.9, 40.8, 7.8), fills=[IT, R("campania", 0, alpha=0.45)], labels=[("L", "Benevento", "BENEVENTO", "benevento", -60, 44)], pins=["benevento"])

# 4 SICILIA
S("4", "Quarto posto: la Sicilia, con sette siti. Nessuno condiviso: sono tutti suoi.",
  map=(14.1, 37.6, 7.3), start=(14.9, 40.8, 5.6), chapter=("Posizione 4", "Sicilia"), fills=[IT, *gia("friuli", "puglia", "piemonte", "lazio", "emilia", "campania"), R("sicilia")],
  labels=[("T", "sette", "7 SITI", "red", (1560, 350), 96)], sfx=[["ding", "sette", -8]])
S("4", "Insieme alla Toscana, è la regione con più siti tutti suoi.",
  map=(12.6, 40.6, 6.4), fills=[IT, R("sicilia", 0), F("toscana", "orange", "Toscana", 0.5)], labels=[("L", "Toscana", "TOSCANA", "toscanac", 0, 40), ("L", "regione", "SICILIA", "siciliac", 0, 40)])
S("4", "Si parte dalla Valle dei Templi di Agrigento e dalla Villa romana del Casale, a Piazza Armerina: tutte e due nella lista dal 1997.", foto=["agrigento"])
S("4", "Per l'Unesco, i mosaici della Villa del Casale sono i più pregiati del mondo romano ancora al loro posto.",
  map=(14.334, 37.366, 11.5), start=(14.1, 37.4, 8.4), labels=[("L", "Casale", "VILLA DEL CASALE", "casale", -60, 42)], pins=["casale"])
S("4", "Nel 2000 le Isole Eolie, che hanno fatto scuola nello studio dei vulcani.", foto=["eolie"])
S("4", "Nel 2002 il Val di Noto: otto città ricostruite in stile barocco dopo il terremoto del 1693, da Catania a Noto, da Ragusa a Modica, fino a Caltagirone e Scicli.", foto=["noto"])
S("4", "Nel 2005 Siracusa, con la necropoli di Pantalica: oltre cinquemila tombe scavate nella roccia.", foto=["siracusa"],
  labels=[("T", "cinquemila", "OLTRE 5.000 TOMBE", "red", (1500, 220), 70)])
S("4", "Nel 2013 l'Etna, che secondo l'Unesco è lo stratovulcano più attivo del mondo.",
  map=(14.993, 37.751, 10.6), start=(14.6, 37.6, 8.0), labels=[("L", "Etna", "ETNA", "etna", -70, 50)], icons=[("🌋", "Etna", (14.993, 37.751), 100)], sfx=[["boom", "stratovulcano", -10]])
S("4", "E nel 2015 Palermo arabo-normanna, con le cattedrali di Cefalù e Monreale.", foto=["palermo"])
S("4", "E ora il podio: tre regioni, con otto, nove e dieci siti.",
  map=(11.0, 45.0, 6.3), start=(13.5, 40.0, 5.6), fills=[IT, *gia("friuli", "puglia", "piemonte", "lazio", "emilia", "campania", "sicilia")],
  icons=[("❓", "otto", (11.2, 43.4), 80), ("❓", "nove", (11.9, 45.6), 80), ("❓", "dieci", (9.7, 45.7), 80)], sfx=[["riser", 0.1, -8]])

# 3 TOSCANA
S("3", "Terzo posto: la Toscana, con otto siti.",
  map=(11.2, 43.4, 7.5), start=(11.0, 45.0, 6.0), chapter=("Posizione 3", "Toscana"), fills=[IT, *gia("friuli", "puglia", "piemonte", "lazio", "emilia", "campania", "sicilia"), R("toscana")],
  labels=[("T", "otto", "8 SITI", "red", (1560, 350), 96)], sfx=[["boom", "otto", -8]])
S("3", "Il primo, nel 1982, è il centro storico di Firenze, la città dei Medici e del Rinascimento.", foto=["firenze"],
  labels=[("T", "1982", "DAL 1982", "red", (1540, 220), 76)])
S("3", "Nel 1987 arriva Piazza del Duomo a Pisa, con la Torre pendente.", foto=["pisa"])
S("3", "Poi una provincia sola ne conta quattro: quella di Siena.",
  map=(11.45, 43.2, 8.6), fills=[IT, R("toscana", 0, alpha=0.35), F("siena_prov", "red", "Siena", 0.65)],
  labels=[("T", "quattro", "4 SITI IN UNA PROVINCIA", "red", (1460, 220), 60)],
  icons=[("📍", "quattro", (11.043, 43.468), 60), ("📍", "quattro", (11.331, 43.318), 60), ("📍", "quattro", (11.679, 43.079), 60), ("📍", "quattro", (11.6, 43.0), 60)])
S("3", "San Gimignano, dove le famiglie ricche costruirono circa settantadue case-torri: oggi ne restano quattordici.", foto=["sangimignano"],
  labels=[("T", "quattordici", "72 TORRI → 14", "red", (1500, 220), 70)])
S("3", "Il centro di Siena, che l'Unesco descrive come l'esempio perfetto di città medievale.", foto=["siena"])
S("3", "Pienza, rifatta nel 1459 per volere di papa Pio Secondo, che era nato proprio lì.", foto=["pienza"])
S("3", "E la Val d'Orcia, con le sue colline.", foto=["valdorcia"])
S("3", "Chiudono le ville e i giardini dei Medici, dodici ville e due giardini sparsi per la regione, e Montecatini Terme, una delle grandi città termali d'Europa insieme a Bath, Vichy e Baden-Baden.",
  map=(10.77, 43.88, 11.0), start=(11.0, 43.6, 8.4), street=True, labels=[("L", "Montecatini", "MONTECATINI TERME", "montecatini", -60, 42)], pins=["montecatini"],
  icons=[("♨️", "termali", (10.8, 43.9), 70)])

# 2 VENETO
S("2", "Secondo posto: il Veneto, con nove siti.",
  map=(11.9, 45.7, 7.5), start=(11.2, 43.4, 6.0), chapter=("Posizione 2", "Veneto"), fills=[IT, *gia("friuli", "puglia", "piemonte", "lazio", "emilia", "campania", "sicilia", "toscana"), R("veneto")],
  labels=[("T", "nove", "9 SITI", "red", (1560, 350), 96)], sfx=[["boom", "nove", -8]])
S("2", "Il primo, nel 1987, è Venezia con la sua laguna: una città costruita su centodiciotto piccole isole.", foto=["venezia"],
  labels=[("T", "centodiciotto", "118 ISOLE", "red", (1540, 220), 76)])
S("2", "Poi Vicenza con le ville di Andrea Palladio, sparse per tutto il Veneto, e nel 2000 la città di Verona, fondata nel primo secolo avanti Cristo.", foto=["vicenza", "verona"])
S("2", "Padova di siti ne ha due. Il primo è l'Orto botanico: secondo l'Unesco è il primo orto botanico del mondo, creato nel 1545.",
  map=(11.88, 45.40, 12.2), start=(11.9, 45.5, 9.0), street=True, labels=[("L", "Padova", "PADOVA", "padova", -60, 46), ("T", "1545", "ANNO 1545", "red", (1540, 220), 76)],
  pins=["padova"])
S("2", "Il secondo, dal 2021, sono i cicli di affreschi del Trecento, con la Cappella degli Scrovegni di Giotto.", foto=["padova2"])
S("2", "Nel 2019 le colline del Prosecco, tra Conegliano e Valdobbiadene.",
  map=(12.15, 45.9, 10.2), start=(11.9, 45.6, 8.6), labels=[("L", "Conegliano", "CONEGLIANO", (12.2967, 45.8867), 55, 40), ("L", "Valdobbiadene", "VALDOBBIADENE", (12.0142, 45.9163), -55, 40)],
  icons=[("🍇", "colline", (12.15, 46.0), 80)])
S("2", "E in comune con altre regioni ci sono le palafitte, la fortezza di Peschiera del Garda e le Dolomiti, con diciotto vette sopra i tremila metri.",
  foto=["dolomiti2"], labels=[("T", "diciotto", "18 VETTE OLTRE 3.000 M", "red", (1460, 220), 60)])

# 1 LOMBARDIA
S("1", "E arriviamo al primo posto: la Lombardia, con dieci siti Unesco.",
  map=(9.8, 45.6, 7.5), start=(11.9, 45.7, 6.0), chapter=("Posizione 1", "Lombardia"), fills=[IT, *gia("friuli", "puglia", "piemonte", "lazio", "emilia", "campania", "sicilia", "toscana", "veneto"), R("lombardia")],
  labels=[("T", "dieci", "10 SITI", "red", (1560, 350), 110)], sfx=[["boom", "dieci", -6]])
S("1", "E la sua storia comincia prima di tutte: nel 1979 le incisioni rupestri della Val Camonica sono il primo sito italiano della lista.",
  map=(10.346, 46.032, 10.8), start=(9.9, 45.7, 7.8), labels=[("L", "Camonica", "VAL CAMONICA", "capodiponte", -60, 44), ("T", "1979", "1979: IL PRIMO", "red", (1500, 220), 76)],
  pins=["capodiponte"])
S("1", "Oltre centoquarantamila figure incise nella roccia, nell'arco di ottomila anni.", foto=["valcamonica"],
  labels=[("T", "centoquarantamila", "OLTRE 140.000 FIGURE", "red", (1480, 220), 64)])
S("1", "Un anno dopo, nel 1980, Santa Maria delle Grazie a Milano, con l'Ultima Cena di Leonardo, dipinta tra il 1495 e il 1497.", foto=["cenacolo"])
S("1", "Nel 1995 Crespi d'Adda, il villaggio costruito attorno a una fabbrica per i suoi operai. Ancora oggi è in parte usato dall'industria.", foto=["crespi"])
S("1", "Nel 2008 Mantova e Sabbioneta, le città dei Gonzaga, a una trentina di chilometri l'una dall'altra.",
  map=(10.64, 45.08, 9.8), start=(10.2, 45.4, 8.0), labels=[("L", "Mantova", "MANTOVA", "mantova", -55, 44), ("L", "Sabbioneta", "SABBIONETA", "sabbioneta", -55, 40)],
  pins=["mantova", "sabbioneta"], routes=[("gonzaga", "trentina", [[10.79, 45.156], [10.489, 44.999]])])
S("1", "Sabbioneta la fondò Vespasiano Gonzaga nel Cinquecento, con le strade disegnate a griglia.", foto=["sabbioneta"])
S("1", "Gli altri sei siti la Lombardia li divide con altre regioni, e due perfino con la Svizzera: la Ferrovia Retica fino a Tirano e il Monte San Giorgio, con i suoi fossili.",
  map=(9.6, 46.1, 7.8), fills=[IT, R("lombardia", 0, alpha=0.5), F("switzerland", "orange", "Svizzera", 0.5)],
  labels=[("L", "Tirano", "TIRANO", "tirano", -55, 40)], pins=["tirano"], icons=[("🚂", "Ferrovia", (10.05, 46.35), 80), ("🦕", "fossili", (8.93, 45.91), 70)])
S("1", "La ferrovia del Bernina è lunga sessantuno chilometri, con cinquantadue tra viadotti e ponti.", foto=["bernina"])
S("1", "Poi le mura venete di Bergamo, i luoghi dei Longobardi a Brescia e Castelseprio, i Sacri Monti, e le palafitte: dieci delle diciannove italiane sono in Lombardia.",
  foto=["bergamo"], labels=[("T", "diciannove", "PALAFITTE: 10 SU 19", "red", (1480, 220), 64)])
S("1", "Numeri alla mano: dieci siti, uno in più del Veneto.",
  map=(10.6, 45.6, 7.0), fills=[IT, R("lombardia", 0, alpha=0.6), F("veneto", "tan", 0, 0.5)],
  labels=[("L", "dieci", "10", "lombardiac", 0, 80, True), ("L", "Veneto", "9", "venetoc", 0, 64)])

# CHIUSURA
S("CHIUSURA", "E chi resta fuori? Due regioni non hanno ancora nessun sito Unesco: la Valle d'Aosta e il Molise.",
  map=(11.0, 43.6, 5.9), fills=[F("italy", "blue", 0, 0.45), F("vda", "orange", "Valle", 0.7), F("molise", "orange", "Molise", 0.7)],
  labels=[("L", "Valle", "VALLE D'AOSTA", "aosta", -50, 40), ("L", "Molise", "MOLISE", "campobasso", -50, 40)])
S("CHIUSURA", "Le Marche ne hanno due: Urbino e i teatri storici entrati nella lista nel 2026. Otto dei dieci teatri sono marchigiani.",
  foto=["urbino", "teatri"])
S("CHIUSURA", "E la lista non è chiusa: altri luoghi italiani sono già candidati.",
  map=(12.4, 42.3, 5.8), fills=[F("italy", "blue", 0, 0.55)], pins_all=True)
S("CHIUSURA", "E tu, quanti di questi siti hai visitato? Scrivilo nei commenti. E se ti piace scoprire l'Italia e il mondo mappa per mappa, iscriviti al canale.",
  foto=["venezia2", "firenze2", "amalfi2", "dolomiti3"])
S("CHIUSURA", "Ci vediamo alla prossima classifica.", map=(12.4, 42.2, 5.6), fills=[F("italy", "blue", 0, 0.5)], fine=True)

GEOMS = {"italy": {"country": "Italy"}, "switzerland": {"country": "Switzerland"}, "france": {"country": "France"},
         "friuli": {"region": ["Friuli-Venezia Giulia"]}, "veneto": {"region": ["Veneto"]}, "trentino": {"region": ["Trentino-Alto Adige/Südtirol"]},
         "puglia": {"region": ["Puglia"]}, "piemonte": {"region": ["Piemonte"]}, "lombardia": {"region": ["Lombardia"]},
         "lazio": {"region": ["Lazio"]}, "emilia": {"region": ["Emilia-Romagna"]}, "campania": {"region": ["Campania"]},
         "sicilia": {"region": ["Sicilia"]}, "toscana": {"region": ["Toscana"]}, "vda": {"region": ["Valle d'Aosta/Vallée d'Aoste"]},
         "molise": {"region": ["Molise"]}, "siena_prov": {"province": ["Siena"]}}
TOP10 = ["capodiponte", "milano", "venezia", "firenze", "roma", "napoli", "agrigento", "casteldelmonte", "torino", "aquileia", "ravenna", "palermo"]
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
        sc = {"text": frase, "tts": tts(frase)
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
          "fonti": "Lista Unesco del patrimonio mondiale (Wikipedia it, 2026); AGI 26/07/2026; Farnesina luglio 2026", "geoms": geoms, "scenes": S_}
    json.dump(sb, open(os.path.join(QUI, "storyboard.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    # copione.md
    out, prev = ["# Le 10 regioni italiane con più siti Unesco — copione\n"], None
    for sez, frase, v in C:
        if sez != prev:
            out.append(f"\n## {'POSIZIONE ' + sez if sez[0].isdigit() else sez}" + (f" — {v['chapter'][1]}" if v.get("chapter") else "") + "\n")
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
