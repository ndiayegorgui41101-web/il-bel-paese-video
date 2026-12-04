#!/usr/bin/env python3
"""I 10 Paesi che comprano più prodotti italiani (export 2025) -> storyboard.json + copione.md
Una scena = 1-2 frasi. Ogni scena è scritta qui con il suo visivo (mappa, stradale, antica, foto).
Export per Paese e regione: Rapporto ICE 2025-2026, Appendice statistica, Tavole 3, 16 e 21 (elaborazioni ICE su dati Istat e OMC, luglio 2026).
Italiani all'estero, espatri e rimpatri 2025: Fondazione Migrantes, Rapporto Italiani nel Mondo 2026 (Sintesi).
Abitanti: Eurostat demo_pjan, 1 gennaio 2025. Coordinate: Wikipedia it / Wikidata (4/12/2026).
Colori: Italia sempre blu; il Paese della posizione in rosso, quelli già svelati in beige.
Uso: python3 genera_storyboard.py [--elenco]"""
import json, os, re, sys, subprocess
QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, "..", "..", "sistema"))
from numeri_it import tts

# coordinate (lon, lat) da Wikipedia it (wiki/coords.json, 4/12/2026); Madrid e Amsterdam da Wikidata (la voce it arrotonda)
P = {"pechino": (116.407526, 39.90403), "shanghai": (121.469167, 31.2325), "amsterdam": (4.883333, 52.366667), "rotterdam": (4.4166, 51.95),
     "bruxelles": (4.352425, 50.846686), "anversa": (4.383333, 51.216667), "varsavia": (21.008433, 52.2323), "londra": (-0.1275, 51.507222),
     "berna": (7.439583, 46.952406), "zurigo": (8.541111, 47.374444), "madrid": (-3.703333, 40.416944), "parigi": (2.351944, 48.856667),
     "washington": (-77.036667, 38.895111), "newyork": (-74.006111, 40.712778), "berlino": (13.383333, 52.516667),
     "milano": (9.19, 45.466944), "roma": (12.482778, 41.893056), "genova": (8.933889, 44.407222), "ventimiglia": (7.608333, 43.790278), "lugano": (8.95, 46.0)}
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


# INTRO (fast pace) — ESPERIMENTO 04/12: domanda allo spettatore nell'intro ("secondo te, chi è il primo?")
S("INTRO", "Seicentoquarantatré miliardi di euro: è il valore delle merci che l'Italia ha venduto all'estero nel 2025, secondo i dati ISTAT.",
  map=(12.5, 42.6, 5.6), start=(20, 30, 2.4), fills=[F("italy", "blue", 0.8, 0.6)],
  labels=[("T", "Seicentoquarantatré", "643 MILIARDI €", "blue", (1500, 220), 96)], sfx=[["riser", 0.05, -8], ["boom", "Seicentoquarantatré", -8]],
  icons=[("📦", "merci", (10.5, 44.8), 90)])
S("INTRO", "Macchinari, farmaci, cibo, vino, navi: ogni giorno partono dai nostri porti verso tutto il mondo.",
  foto=["intro1", "intro2", "intro3", "intro4"])
S("INTRO", "Secondo l'Organizzazione mondiale del commercio, siamo il quinto esportatore di merci al mondo, dopo Cina, Stati Uniti, Germania e Giappone.",
  map=(60, 30, 2.6), fills=[F("italy", "blue", 0.3, 0.6), F("china", "orange", "Cina", 0.55), F("usa", "orange", "Stati Uniti", 0.55),
                            F("germany", "orange", "Germania", 0.55), F("japan", "orange", "Giappone", 0.55)],
  labels=[("T", "quinto", "5° AL MONDO", "blue", (1500, 220), 90)], sfx=[["ding", "quinto", -8]])
S("INTRO", "Ma chi li compra, i prodotti italiani? Vediamo i dieci Paesi che spendono di più per il made in Italy, dal decimo al primo.",
  map=(40, 38, 2.6), fills=[F("italy", "blue", 0.3, 0.6)],
  labels=[("T", "dieci", "TOP 10", "blue", (1560, 220), 110)], pins_all=True, sfx=[["boom", "dieci", -8]])
S("INTRO", "Prima, un piccolo gioco: secondo te chi è il primo? I tedeschi, gli americani o i francesi? Scrivilo nei commenti: alla fine vediamo chi ha indovinato.",
  map=(-30, 45, 2.9), fills=[F("italy", "blue", 0, 0.6), F("germany", "red", "tedeschi", 0.5), F("usa", "red", "americani", 0.5), F("france", "red", "francesi", 0.5)],
  icons=[("❓", "tedeschi", (10.4, 51.2), 80), ("❓", "americani", (-98, 39), 110), ("❓", "francesi", (2.4, 46.6), 80)],
  labels=[("T", "Scrivilo", "SCRIVILO NEI COMMENTI", "blue", (1400, 220), 58)])
S("INTRO", "Partiamo da chi è appena fuori. Dodicesima l'Austria, con tredici miliardi. E poco più in basso gli Emirati Arabi Uniti, che nel 2025 sono cresciuti di quasi il venti per cento.",
  map=(30, 40, 3.6), fills=[F("italy", "blue", 0, 0.55), F("austria", "tan", "Austria", 0.5), F("uae", "orange", "Emirati", 0.55)],
  labels=[("L", "Austria", "AUSTRIA 13,2 MLD €", (14.5, 47.6), -50, 46, True), ("L", "Emirati", "EMIRATI +19,7%", (54.3, 24.0), -50, 46, True)])

# 10 CINA
S("10", "Al decimo posto c'è il Paese più lontano della classifica: la Cina. Nel 2025 ha comprato merci italiane per quattordici miliardi e trecento milioni di euro.",
  map=(110, 34, 3.6), start=(40, 40, 2.8), chapter=("Posizione 10", "Cina"), fills=[F("italy", "blue", 0, 0.5), F("china", "red", 2.0)],
  labels=[("T", "quattordici", "14,3 MILIARDI €", "red", (1500, 350), 86)], pins=["pechino"], sfx=[["coin", "quattordici", -8]])
S("10", "Una volta la Cina contava di più. Nel 2021 valeva il tre per cento del nostro export; oggi poco più del due.",
  map=(112, 33, 4.0), fills=[F("china", "red")],
  labels=[("T", "2021", "2021: 3,0%", "orange", (1500, 220), 70), ("T", "oggi", "2025: 2,2%", "red", (1500, 330), 70)])
S("10", "Nell'ultimo anno le vendite sono scese del sei virgola sei per cento. Secondo l'Agenzia ICE sono calati soprattutto tessile, abbigliamento, pelletteria e macchinari.",
  foto=["shanghai"], labels=[("T", "sei virgola sei", "-6,6% IN UN ANNO", "red", (1460, 220), 64)])
S("10", "Pesano anche la crescita delle fabbriche cinesi e i gusti dei consumatori, che cambiano. A salire, invece, sono i farmaci italiani.",
  map=(116.4, 39.9, 9.5), start=(116.4, 39.9, 6.5), street=False, fills=[F("china", "red", 0, 0.3)],
  labels=[("L", "fabbriche", "PECHINO", "pechino", -60, 46)], icons=[("💊", "farmaci", (116.9, 39.6), 80)], pins=["pechino"])
S("10", "Dal 2021 il nostro export verso la Cina è sceso in media del due per cento all'anno: l'unico Paese della classifica in calo in questi quattro anni.",
  map=(105, 35, 3.4), fills=[F("china", "red", 0, 0.5)], labels=[("T", "due per cento", "-2,2% L'ANNO DAL 2021", "red", (1460, 220), 60)])
S("10", "E la Cina è entrata nei primi dieci proprio nel 2025: l'anno prima era undicesima.", foto=["pechino"],
  labels=[("T", "undicesima", "2024: 11° POSTO", "orange", (1500, 220), 66)])
S("10", "Il motivo è la Turchia, che era decima. Lì le nostre vendite sono scese del ventitré per cento, soprattutto per i gioielli, dopo un 2024 eccezionale.",
  map=(35, 39, 5.0), fills=[F("italy", "blue", 0, 0.5), F("turkey", "red", 0.5)],
  labels=[("L", "Turchia", "TURCHIA", (35, 39), 0, 54), ("T", "ventitré", "-23,1%", "red", (1500, 220), 96)],
  icons=[("💍", "gioielli", (33.5, 38.0), 80)], sfx=[["boom", "ventitré", -8]])

# 9 PAESI BASSI
S("9", "Spostandoci in Europa, nono posto: i Paesi Bassi, con diciotto miliardi e novecento milioni di euro.",
  map=(5.3, 52.2, 6.8), start=(12, 47, 4.4), chapter=("Posizione 9", "Paesi Bassi"),
  fills=[F("italy", "blue", 0, 0.5), F("china", "tan", 0, 0.3), F("netherlands", "red", 1.8)],
  labels=[("T", "diciotto", "18,9 MILIARDI €", "red", (1500, 350), 86)], pins=["amsterdam"], sfx=[["coin", "diciotto", -8]])
S("9", "Rispetto al 2024 è un piccolo passo indietro: meno uno virgola otto per cento, e una posizione persa.",
  map=(5.0, 52.3, 7.4), fills=[F("netherlands", "red")], labels=[("T", "meno uno", "-1,8%", "red", (1500, 220), 96)])
S("9", "Secondo Eurostat, nei Paesi Bassi vivono poco più di diciotto milioni di persone: fanno più di mille euro di merci italiane per ogni abitante.",
  foto=["amsterdam"], labels=[("T", "mille euro", "OLTRE 1.000 € A TESTA", "red", (1460, 220), 60)])
S("9", "E ci vanno anche gli italiani: nel 2025 si sono trasferiti qui tremilasettecentonovantasette connazionali, secondo il Rapporto Italiani nel Mondo della Fondazione Migrantes.",
  map=(4.88, 52.37, 9.8), start=(5.2, 52.2, 7.4), fills=[F("netherlands", "red", 0, 0.3)],
  labels=[("L", "trasferiti", "AMSTERDAM", "amsterdam", -60, 46), ("T", "tremilasettecentonovantasette", "3.797 ITALIANI NEL 2025", "blue", (1460, 220), 58)],
  pins=["amsterdam"], icons=[("🧳", "connazionali", (5.1, 52.2), 70)])
S("9", "E poco più a sud, sul delta del Reno e della Mosa, c'è Rotterdam.", foto=["rotterdam"])

# 8 BELGIO
S("8", "Poco più a sud, ottavo posto: il Belgio, con venti miliardi di euro.",
  map=(4.5, 50.6, 7.2), chapter=("Posizione 8", "Belgio"),
  fills=[F("italy", "blue", 0, 0.5), F("netherlands", "tan", 0, 0.3), F("belgium", "red", 1.8)],
  labels=[("T", "venti", "20 MILIARDI €", "red", (1500, 350), 90)], pins=["bruxelles"], sfx=[["coin", "venti", -8]])
S("8", "Nel 2025 ha superato proprio i Paesi Bassi, con una crescita del quattro virgola tre per cento.",
  map=(4.8, 51.4, 6.9), fills=[F("belgium", "red"), F("netherlands", "orange", "Paesi Bassi", 0.4)],
  labels=[("T", "quattro virgola tre", "+4,3%", "red", (1500, 220), 96)], icons=[("⬆️", "superato", (4.5, 50.5), 80)])
S("8", "Il Belgio ha meno di dodici milioni di abitanti. Per ognuno, sono circa millesettecento euro di prodotti italiani all'anno.",
  foto=["bruxelles"], labels=[("T", "millesettecento", "≈ 1.700 € A TESTA", "red", (1460, 220), 64)])
S("8", "Ed è un legame antico. Nel Novecento, ricorda la Fondazione Migrantes, molti italiani partivano per lavorare nelle miniere di carbone belghe.",
  vintage=(4.8, 50.6, 7.0, ["v_belgium", "v_italy", "v_france", "v_netherlands", "v_germany"]), year="Novecento",
  icons=[("⛏️", "miniere", (4.4, 50.4), 90)], labels=[("Lv", "belghe", "BELGIO", (4.5, 50.9), 0, 60)])
S("8", "Ancora oggi il Belgio è tra i primi dieci Paesi del mondo per numero di italiani residenti.", foto=["anversa"])

# 7 POLONIA
S("7", "Settimo posto, e ci spostiamo verso est: la Polonia, con venti miliardi e ottocento milioni di euro.",
  map=(19.4, 52.0, 5.9), chapter=("Posizione 7", "Polonia"),
  fills=[F("italy", "blue", 0, 0.5), F("belgium", "tan", 0, 0.3), F("netherlands", "tan", 0, 0.3), F("poland", "red", 1.8)],
  labels=[("T", "venti", "20,8 MILIARDI €", "red", (1500, 350), 86)], pins=["varsavia"], sfx=[["coin", "venti", -8]])
S("7", "È uno dei mercati che crescono con più costanza: dal 2021 le nostre vendite in Polonia sono aumentate in media del sei per cento all'anno.",
  map=(19.6, 51.8, 6.3), fills=[F("poland", "red")], labels=[("T", "sei per cento", "+6% L'ANNO DAL 2021", "red", (1460, 220), 64)],
  icons=[("📈", "crescono", (21.0, 51.0), 90)])
S("7", "E solo nell'ultimo anno, più cinque virgola nove per cento.", foto=["varsavia"],
  labels=[("T", "cinque virgola nove", "+5,9% NEL 2025", "red", (1460, 220), 64)])
S("7", "Secondo Eurostat la Polonia ha trentasei milioni e mezzo di abitanti: per ognuno, circa cinquecentosettanta euro di merci italiane.",
  map=(21.01, 52.23, 10.5), start=(19.5, 52.0, 6.5), fills=[F("poland", "red", 0, 0.3)],
  labels=[("L", "Polonia", "VARSAVIA", "varsavia", -60, 46), ("T", "cinquecentosettanta", "≈ 570 € A TESTA", "red", (1460, 220), 64)], pins=["varsavia"])
S("7", "Meno di olandesi e belgi, ma con un mercato che continua a salire.", foto=["cracovia"])

# 6 REGNO UNITO
S("6", "Attraversiamo la Manica. Sesto posto: il Regno Unito, con quasi ventisette miliardi di euro.",
  map=(-2.5, 54.0, 5.3), start=(8, 50, 4.4), chapter=("Posizione 6", "Regno Unito"),
  fills=[F("italy", "blue", 0, 0.5), F("poland", "tan", 0, 0.3), F("uk", "red", 1.8)],
  labels=[("T", "ventisette", "27 MILIARDI €", "red", (1500, 350), 90)], pins=["londra"], sfx=[["coin", "ventisette", -8]])
S("6", "Dal 2020 il Regno Unito non fa più parte dell'Unione Europea. Ma resta il nostro sesto cliente.",
  map=(-3.0, 53.5, 5.0), fills=[F("uk", "red", 0, 0.5), F("italy", "blue", 0, 0.5)], labels=[("T", "2020", "FUORI DALL'UE DAL 2020", "red", (1460, 220), 60)])
S("6", "È uno dei tre Paesi della classifica dove nel 2025 abbiamo venduto meno, insieme a Cina e Paesi Bassi: meno uno virgola quattro per cento.",
  map=(-1.5, 53.0, 5.8), fills=[F("uk", "red")], labels=[("T", "meno uno", "-1,4%", "red", (1500, 220), 96)])
S("6", "Una volta, nel 2021, pesava il quattro e mezzo per cento del nostro export. Oggi il quattro virgola due.", foto=["londra"],
  labels=[("T", "2021", "2021: 4,5%", "orange", (1500, 220), 66), ("T", "Oggi", "2025: 4,2%", "red", (1500, 320), 66)])
S("6", "Ma per i giovani italiani resta una meta molto amata: nel 2025 si sono trasferiti nel Regno Unito undicimilacentosessantasette connazionali.",
  map=(-0.1275, 51.5072, 10.5), start=(-1.5, 52.5, 6.8), fills=[F("uk", "red", 0, 0.3)],
  labels=[("L", "trasferiti", "LONDRA", "londra", -60, 46), ("T", "undicimilacentosessantasette", "11.167 ITALIANI NEL 2025", "blue", (1460, 220), 58)],
  pins=["londra"], icons=[("🧳", "connazionali", (-0.6, 51.7), 70)])

# 5 SVIZZERA
S("5", "Quinto posto, e siamo proprio al confine: la Svizzera, con trentacinque miliardi e cento milioni di euro.",
  map=(8.6, 46.5, 7.0), start=(2, 50, 5.0), chapter=("Posizione 5", "Svizzera"),
  fills=[F("italy", "blue", 0, 0.55), F("uk", "tan", 0, 0.3), F("switzerland", "red", 1.8)],
  labels=[("T", "trentacinque", "35,1 MILIARDI €", "red", (1500, 350), 86)], pins=["berna"], sfx=[["coin", "trentacinque", -8]])
S("5", "È il Paese dove il nostro export è cresciuto di più: più sedici virgola tre per cento in un solo anno.",
  map=(8.3, 46.8, 7.5), fills=[F("italy", "blue", 0, 0.55), F("switzerland", "red")],
  labels=[("T", "sedici", "+16,3%", "red", (1500, 220), 110)], icons=[("📈", "cresciuto", (7.4, 47.3), 90)], sfx=[["boom", "sedici", -8]])
S("5", "Ma secondo l'Agenzia ICE il merito è soprattutto dei metalli preziosi, in un anno in cui il prezzo dell'oro è salito molto.",
  foto=["zurigo"], labels=[("T", "metalli preziosi", "METALLI PREZIOSI", "orange", (1460, 220), 64)])
S("5", "Facciamo un conto. La Svizzera ha poco più di nove milioni di abitanti: fanno quasi tremilanovecento euro di merci italiane a testa.",
  map=(8.54, 47.37, 9.0), start=(8.2, 46.8, 7.6), fills=[F("switzerland", "red", 0, 0.35)],
  labels=[("T", "tremilanovecento", "≈ 3.900 € A TESTA", "red", (1460, 220), 70)], icons=[("🪙", "merci", (8.9, 47.1), 90)],
  sfx=[["coin", "tremilanovecento", -6]])
S("5", "Più del triplo di un olandese, e il valore più alto di tutta la classifica.",
  map=(6.5, 49.5, 5.2), fills=[F("italy", "blue", 0, 0.5), F("switzerland", "red", 0, 0.6), F("netherlands", "orange", "olandese", 0.45)],
  labels=[("L", "triplo", "3.900 €", (8.2, 46.8), 0, 54, True), ("L", "olandese", "1.050 €", (5.5, 52.3), 0, 46)])
S("5", "Ed è anche la terza meta di chi parte dall'Italia: dodicimilaquindici espatri nel 2025.", foto=["lugano"],
  labels=[("T", "dodicimilaquindici", "12.015 ITALIANI NEL 2025", "blue", (1460, 220), 58)])
S("5", "Del resto la Svizzera ha una lunga storia di emigrazione italiana: secondo la Fondazione Migrantes, dopo la Germania è il Paese europeo con più italiani residenti.",
  map=(8.95, 46.0, 9.2), start=(8.5, 46.6, 7.6), fills=[F("italy", "blue", 0, 0.55), F("switzerland", "red", 0, 0.4)],
  labels=[("L", "Svizzera", "LUGANO", "lugano", -60, 44)], pins=["lugano"], icons=[("🧳", "italiani", (8.6, 46.4), 70)])

# 4 SPAGNA
S("4", "Quarto posto: la Spagna, con trentotto miliardi e duecento milioni di euro.",
  map=(-3.7, 40.2, 5.6), start=(6, 45, 4.6), chapter=("Posizione 4", "Spagna"),
  fills=[F("italy", "blue", 0, 0.5), F("switzerland", "tan", 0, 0.3), F("spain", "red", 1.8)],
  labels=[("T", "trentotto", "38,2 MILIARDI €", "red", (1500, 350), 86)], pins=["madrid"], sfx=[["coin", "trentotto", -8]])
S("4", "Qui la crescita è stata del dieci virgola sei per cento: dopo la Svizzera, il balzo più grande della classifica.",
  map=(-3.5, 40.0, 6.0), fills=[F("spain", "red")], labels=[("T", "dieci virgola sei", "+10,6%", "red", (1500, 220), 110)])
S("4", "E dal 2021 le nostre vendite in Spagna sono cresciute in media di quasi il dieci per cento all'anno, il ritmo più alto tra i primi dieci.",
  map=(-3.6, 40.3, 5.9), fills=[F("spain", "red")], labels=[("T", "dieci per cento", "+9,9% L'ANNO DAL 2021", "red", (1460, 220), 60)], icons=[("📈", "cresciute", (-1.5, 41.5), 90)])
S("4", "Secondo l'ICE sono cresciuti un po' tutti i settori: farmaci, macchinari, cibo e mezzi di trasporto.",
  foto=["madrid"], icons=[])
S("4", "Una volta la Spagna valeva il cinque per cento del nostro export. Oggi quasi il sei.",
  map=(-3.70, 40.42, 10.0), start=(-3.5, 40.2, 6.4), fills=[F("spain", "red", 0, 0.3)],
  labels=[("L", "Spagna", "MADRID", "madrid", -60, 46), ("T", "cinque", "2021: 5,0%", "orange", (1500, 220), 66), ("T", "Oggi", "2025: 5,9%", "red", (1500, 320), 66)],
  pins=["madrid"])
S("4", "Ed è la prima meta degli italiani che partono: nel 2025 sono stati tredicimiladuecentoquarantaquattro, secondo la Fondazione Migrantes.",
  foto=["barcellona"], labels=[("T", "tredicimiladuecentoquarantaquattro", "13.244 ITALIANI NEL 2025", "blue", (1460, 220), 58)])
S("4", "E ora il podio. Tre Paesi, con una distanza enorme da tutti gli altri.",
  map=(-30, 45, 2.9), fills=[F("italy", "blue", 0, 0.6), F("spain", "tan", 0, 0.3), F("germany", "red", "Tre", 0.5), F("usa", "red", "Tre", 0.5), F("france", "red", "Tre", 0.5)],
  icons=[("❓", "Tre", (10.4, 51.2), 80), ("❓", "Tre", (-98, 39), 110), ("❓", "Tre", (2.4, 46.6), 80)], sfx=[["riser", 0.1, -8]])

# 3 FRANCIA
S("3", "Terzo posto: la Francia, con sessantacinque miliardi di euro: quasi ventisette miliardi più della Spagna.",
  map=(2.5, 46.5, 5.4), start=(-10, 45, 3.6), chapter=("Posizione 3", "Francia"),
  fills=[F("italy", "blue", 0, 0.55), F("spain", "tan", 0, 0.3), F("france", "red", 1.8)],
  labels=[("T", "sessantacinque", "65 MILIARDI €", "red", (1500, 350), 90)], pins=["parigi"], sfx=[["boom", "sessantacinque", -8]])
S("3", "Il dieci per cento di tutto quello che vendiamo all'estero va oltralpe.",
  map=(2.2, 46.8, 5.8), fills=[F("france", "red")], labels=[("T", "dieci per cento", "10,1% DEL NOSTRO EXPORT", "red", (1460, 220), 60)])
S("3", "Ed è un vicino di casa: il confine corre dalle Alpi fino al mare, vicino a Ventimiglia.",
  map=(7.2, 44.6, 7.4), start=(6.9, 45.8, 7.0), fills=[F("italy", "blue", 0, 0.55), F("france", "red", 0, 0.5)],
  labels=[("L", "Ventimiglia", "VENTIMIGLIA", "ventimiglia", -60, 44)], pins=["ventimiglia"])
S("3", "Nel 2025 le nostre vendite in Francia sono cresciute del cinque virgola tre per cento.", foto=["parigi"],
  labels=[("T", "cinque virgola tre", "+5,3%", "red", (1500, 220), 96)])
S("3", "E la Francia è tra i Paesi con più italiani residenti: solo nel 2025 ci si sono trasferiti novemilatrecentoventi connazionali.",
  foto=["lione"], labels=[("T", "novemilatrecentoventi", "9.320 ITALIANI NEL 2025", "blue", (1460, 220), 58)])
S("3", "Ma per salire più in alto non basta: al secondo posto mancano più di quattro miliardi e mezzo.",
  map=(-30, 45, 2.9), fills=[F("italy", "blue", 0, 0.55), F("france", "red", 0, 0.5)],
  labels=[("T", "quattro miliardi", "-4,6 MILIARDI", "red", (1500, 220), 86)], icons=[("❓", "secondo", (-60, 40), 110)])

# 2 STATI UNITI
S("2", "Secondo posto, e attraversiamo l'Atlantico: gli Stati Uniti, con sessantanove miliardi e seicento milioni di euro.",
  map=(-98, 39, 3.6), start=(-30, 45, 2.8), chapter=("Posizione 2", "Stati Uniti"),
  fills=[F("italy", "blue", 0, 0.55), F("usa", "red", 1.8)],
  labels=[("T", "sessantanove", "69,6 MILIARDI €", "red", (1500, 350), 86)], pins=["washington"], sfx=[["boom", "sessantanove", -8]])
S("2", "Sono il primo mercato fuori dall'Unione Europea, e crescono: più sette virgola due per cento in un anno.",
  map=(-95, 39, 4.0), fills=[F("usa", "red")], labels=[("T", "sette virgola due", "+7,2%", "red", (1500, 220), 110)])
S("2", "Eppure è stato un anno complicato, per via dei dazi. Secondo l'Agenzia ICE, il dazio medio sui prodotti italiani è passato dal due virgola tre per cento di fine 2024 all'undici per cento di fine 2025.",
  map=(-74.0, 40.71, 9.5), start=(-90, 39, 4.4), fills=[F("usa", "red", 0, 0.3)],
  labels=[("T", "due virgola tre", "DAZI 2024: 2,3%", "orange", (1500, 220), 66), ("T", "undici", "DAZI 2025: 11%", "red", (1500, 320), 66)],
  icons=[("📦", "dazi", (-74.3, 40.6), 80)], sfx=[["boom", "undici", -8]])
S("2", "E allora come sono cresciute le vendite? Grazie a due settori: i farmaci, e le navi e gli aerei.", foto=["newyork"],
  icons=[])
S("2", "In tutto il 2025, i farmaci sono stati il motore del nostro export: secondo l'ICE, le vendite all'estero dell'industria farmaceutica sono salite del ventotto virgola cinque per cento.",
  map=(-74.0, 40.71, 10.5), start=(-74.0, 40.71, 9.0), fills=[F("usa", "red", 0, 0.3)], labels=[("T", "ventotto", "FARMACI +28,5%", "red", (1500, 220), 76)],
  icons=[("💊", "farmaci", (-74.2, 40.75), 90)], sfx=[["coin", "ventotto", -8]])
S("2", "I prodotti più tradizionali, come i macchinari e il cibo, sono invece calati.",
  map=(-77.04, 38.9, 9.0), start=(-74.0, 40.7, 8.0), fills=[F("usa", "red", 0, 0.3)],
  labels=[("L", "tradizionali", "WASHINGTON", "washington", -60, 46)], pins=["washington"])
S("2", "Una volta, nel 2021, gli Stati Uniti valevano il nove e mezzo per cento del nostro export. Oggi quasi l'undici.", foto=["newyork2"],
  labels=[("T", "nove e mezzo", "2021: 9,5%", "orange", (1500, 220), 66), ("T", "Oggi", "2025: 10,8%", "red", (1500, 320), 66)])
S("2", "E per gli italiani che partono, gli Stati Uniti sono la prima meta fuori dall'Europa: seimiladuecentocinquantotto espatri nel 2025, secondo la Fondazione Migrantes.",
  foto=["newyork3"], labels=[("T", "seimiladuecentocinquantotto", "6.258 ITALIANI NEL 2025", "blue", (1460, 220), 58)])
S("2", "E la distanza dal primo posto si è accorciata: ormai mancano solo due miliardi e mezzo.",
  map=(-30, 45, 2.9), fills=[F("italy", "blue", 0, 0.55), F("usa", "red", 0, 0.5), F("france", "tan", 0, 0.3)],
  labels=[("T", "due miliardi", "-2,6 MILIARDI", "red", (1500, 220), 86)], icons=[("❓", "primo", (10.4, 51.2), 90)])

# 1 GERMANIA
S("1", "E arriviamo al primo posto. Se hai detto Germania, hai indovinato.",
  map=(10.4, 51.0, 5.5), start=(-30, 45, 2.9), chapter=("Posizione 1", "Germania"),
  fills=[F("italy", "blue", 0, 0.55), F("usa", "tan", 0, 0.3), F("france", "tan", 0, 0.3), F("germany", "red", 1.8)],
  pins=["berlino"], sfx=[["boom", "Germania", -6]])
S("1", "La Germania compra merci italiane per settantadue miliardi e duecento milioni di euro: più di un euro su nove di tutto il nostro export.",
  map=(10.4, 51.0, 6.0), fills=[F("italy", "blue", 0, 0.55), F("germany", "red")],
  labels=[("T", "settantadue", "72,2 MILIARDI €", "red", (1500, 220), 96), ("T", "nove", "11,2% DEL NOSTRO EXPORT", "red", (1460, 340), 58)],
  sfx=[["coin", "settantadue", -6]])
S("1", "Ma il primato si assottiglia. Nel 2021 la Germania valeva quasi il tredici per cento del nostro export; oggi l'undici.", foto=["berlino"],
  labels=[("T", "tredici", "2021: 13,0%", "orange", (1500, 220), 66), ("T", "oggi", "2025: 11,2%", "red", (1500, 320), 66)])
S("1", "Nel 2025 le vendite sono cresciute solo del due virgola quattro per cento: meno che negli Stati Uniti.",
  map=(13.38, 52.52, 9.6), start=(10.4, 51.0, 6.4), fills=[F("germany", "red", 0, 0.3)],
  labels=[("L", "vendite", "BERLINO", "berlino", -60, 46), ("T", "due virgola quattro", "+2,4%", "red", (1500, 220), 96)], pins=["berlino"])
S("1", "Con la Germania c'è anche un legame di persone. Secondo la Fondazione Migrantes ci vivono quasi ottocentocinquantacinquemila italiani: la seconda comunità italiana del mondo, dopo l'Argentina.",
  foto=["monacobav"], labels=[("T", "ottocentocinquantacinquemila", "QUASI 855.000 ITALIANI", "blue", (1460, 220), 60)])
S("1", "E nel 2025 la Germania è stata anche il primo Paese da cui gli italiani sono tornati a casa: novemiladuecentotré rimpatri.",
  map=(11.0, 47.5, 4.9), start=(10.4, 51.0, 6.0), fills=[F("italy", "blue", 0, 0.6), F("germany", "red", 0, 0.5)],
  labels=[("T", "novemiladuecentotré", "9.203 RIENTRI NEL 2025", "blue", (1460, 220), 60)], icons=[("🏠", "casa", (12.5, 42.5), 90)],
  routes=[("rientro", "tornati", [list(P["berlino"]), [11.6, 48.1], [11.3, 46.5], list(P["roma"])])])

# CHIUSURA
S("CHIUSURA", "E da dove partono tutte queste merci? Più di un quarto da una sola regione: la Lombardia, con centosessantasette miliardi di euro.",
  map=(9.9, 45.6, 7.4), start=(12.5, 42.5, 5.8), fills=[F("italy", "blue", 0, 0.4), F("lombardia", "blue", "Lombardia", 0.85)],
  labels=[("L", "Lombardia", "LOMBARDIA", "milano", -70, 50), ("T", "centosessantasette", "167 MILIARDI €", "blue", (1500, 220), 86)],
  pins=["milano"], sfx=[["coin", "centosessantasette", -8]])
S("CHIUSURA", "Seguono Emilia-Romagna, Veneto e Toscana, che nel 2025 è cresciuta più di tutte: più ventuno per cento.",
  map=(11.3, 44.3, 6.7), fills=[F("italy", "blue", 0, 0.4), F("emilia", "blue", "Emilia", 0.8), F("veneto", "blue", "Veneto", 0.8), F("toscana", "blue", "Toscana", 0.8)],
  labels=[("L", "Emilia", "EMILIA-ROMAGNA", (11.0, 44.55), 0, 40), ("L", "Veneto", "VENETO", (11.85, 45.65), 0, 40),
          ("L", "Toscana", "TOSCANA", (11.1, 43.35), 0, 40), ("T", "ventuno", "TOSCANA +21%", "blue", (1500, 220), 76)])
S("CHIUSURA", "Poi il Piemonte, con quasi sessantadue miliardi. Il Mezzogiorno, tutto insieme, vale circa il dieci per cento dell'export italiano.",
  map=(12.5, 41.8, 5.9), fills=[F("italy", "blue", 0, 0.4), F("piemonte", "blue", "Piemonte", 0.8), F("sud", "orange", "Mezzogiorno", 0.45)],
  labels=[("L", "Piemonte", "PIEMONTE", (7.9, 45.05), 0, 40), ("T", "dieci per cento", "SUD: 10%", "orange", (1500, 220), 76)])
S("CHIUSURA", "E queste sono solo le merci. Poi ci sono i servizi, a cominciare dal turismo: nel 2025 l'Italia ne ha venduti all'estero per centoquarantotto miliardi e seicento milioni, con la spinta del Giubileo.",
  foto=["roma"], labels=[("T", "centoquarantotto", "SERVIZI: 148,6 MILIARDI €", "blue", (1460, 220), 58)])
S("CHIUSURA", "E numeri alla mano, i primi tre Paesi della classifica, Germania, Stati Uniti e Francia, da soli comprano quasi un terzo di tutto il made in Italy venduto all'estero.",
  map=(-30, 45, 2.9), fills=[F("italy", "blue", 0, 0.6), F("germany", "red", 0, 0.5), F("usa", "red", 0, 0.5), F("france", "red", 0, 0.5)],
  labels=[("T", "un terzo", "TOP 3: 32%", "red", (1500, 220), 90)])
S("CHIUSURA", "E tu, quale prodotto italiano porteresti a un amico che vive all'estero? Scrivilo nei commenti. E se ti piace scoprire l'Italia e il mondo mappa per mappa, iscriviti al canale.",
  foto=["chiusura1", "chiusura2", "chiusura3", "chiusura4"])
S("CHIUSURA", "Ci vediamo alla prossima classifica.", map=(12.4, 42.2, 5.6), fills=[F("italy", "blue", 0, 0.5)], fine=True)

GEOMS = {"italy": {"country": "Italy"}, "china": {"country": "China"}, "usa": {"country": "United States of America"},
         "germany": {"country": "Germany"}, "japan": {"country": "Japan"}, "france": {"country": "France"}, "turkey": {"country": "Turkey"},
         "netherlands": {"country": "Netherlands"}, "belgium": {"country": "Belgium"}, "poland": {"country": "Poland"},
         "uk": {"country": "United Kingdom"}, "switzerland": {"country": "Switzerland"}, "spain": {"country": "Spain"},
         "lombardia": {"region": ["Lombardia"]}, "emilia": {"region": ["Emilia-Romagna"]}, "veneto": {"region": ["Veneto"]},
         "toscana": {"region": ["Toscana"]}, "piemonte": {"region": ["Piemonte"]},
         "sud": {"region": ["Abruzzo", "Molise", "Campania", "Puglia", "Basilicata", "Calabria", "Sicilia", "Sardegna"]},
         "austria": {"country": "Austria"}, "uae": {"country": "United Arab Emirates"}}
TOP10 = ["pechino", "amsterdam", "bruxelles", "varsavia", "londra", "berna", "madrid", "parigi", "washington", "berlino"]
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
          "fonti": "Rapporto ICE 2025-2026 su dati ISTAT e OMC; Fondazione Migrantes RIM 2026; Eurostat demo_pjan", "geoms": geoms, "scenes": S_}
    json.dump(sb, open(os.path.join(QUI, "storyboard.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    # copione.md
    out, prev = ["# I 10 Paesi che comprano più prodotti italiani — copione\n"], None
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
