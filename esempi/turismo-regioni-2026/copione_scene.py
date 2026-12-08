# Le 10 regioni d'Europa con più turisti (Eurostat tour_occ_nin2, anno 2024) — scene del copione
# Fonte dei numeri: Eurostat, tabella tour_occ_nin2 (notti trascorse negli esercizi ricettivi, NUTS 2, aggiornata il 20/10/2026),
# anno 2024: per l'Italia coincide al numero con l'Istat ("I flussi turistici - Anno 2024", 9/3/2026, prospetti 3 e 4).
# Il 2025 è escluso: per l'Italia Eurostat dà +15%, l'Istat +2,3% (Stat Flash IV trim. 2025): dato incerto = fuori.
# Popolazione: Eurostat demo_r_d2jan, 1/1/2024. Fatti sui luoghi: Wikipedia it (wiki/, 8/12/2026).
# Coordinate: Wikipedia it (wiki/coords.json, 8/12/2026).

P = {"teide": (-16.643611, 28.272639), "santacruz": (-16.25, 28.45), "laspalmas": (-15.4167, 28.15),
     "barcellona": (2.176944, 41.3825), "sagrada": (2.17433, 41.40369), "dubrovnik": (18.108333, 42.640278),
     "spalato": (16.433333, 43.5), "parigi": (2.351944, 48.856667), "versailles": (2.120278, 48.804722),
     "granada": (-3.6, 37.183333), "palma": (2.65, 39.566667), "venezia": (12.331944, 45.439722),
     "cavallino": (12.453845, 45.453673), "jesolo": (12.640833, 45.533889), "bibione": (13.053889, 45.635833),
     "nizza": (7.268333, 43.701944), "marsiglia": (5.377223, 43.2975), "montebianco": (6.865, 45.832778),
     "chamonix": (6.866667, 45.916667), "lione": (4.834167, 45.766944), "valencia": (-0.366667, 39.483333),
     "benidorm": (-0.131389, 38.534167), "roma": (12.482778, 41.893056), "bolzano": (11.35478, 46.498113),
     "antalya": (30.69556, 36.90812), "lisbona": (-9.183333, 38.7), "firenze": (11.255833, 43.771389),
     "milano": (9.19, 45.4669), "traforo": (6.92138, 45.84673), "caorle": (12.887575, 45.600261), "fuerteventura": (-14.0, 28.4)}

GEOMS = {"italy": {"country": "Italy"}, "portugal": {"country": "Portugal"}, "switzerland": {"country": "Switzerland"},
         "spain": {"country": "Spain"}, "france": {"country": "France", "bbox": [-6, 41, 10, 52]},
         "croatia": {"country": "Croatia"}, "turkey": {"country": "Turkey"}, "slovenia": {"country": "Slovenia"}, "bosnia": {"country": "Bosnia and Herzegovina"}, "austria": {"country": "Austria"},
         "canarie": {"nuts": ["ES70"]}, "catalogna": {"nuts": ["ES51"]}, "hr_adriatica": {"nuts": ["HR03"]},
         "idf": {"nuts": ["FR10"]}, "andalusia": {"nuts": ["ES61"]}, "baleari": {"nuts": ["ES53"]},
         "veneto": {"nuts": ["ITH3"]}, "paca": {"nuts": ["FRL0"]}, "rhonealpes": {"nuts": ["FRK2"]},
         "valenciana": {"nuts": ["ES52"]}, "lazio": {"nuts": ["ITI4"]}, "toscana": {"nuts": ["ITI1"]},
         "lombardia": {"nuts": ["ITC4"]}, "bolzano_p": {"nuts": ["ITH1"]}}

TOP10 = ["valencia", "lione", "nizza", "venezia", "palma", "granada", "parigi", "dubrovnik", "barcellona", "laspalmas"]


def scene(S, F):
    # INTRO — ESPERIMENTO 08/12: si apre con un confronto a sorpresa (una regione contro un Paese intero), senza svelare quale
    S("INTRO", "Una sola regione italiana, in un anno, ospita più notti di turisti di tutta la Svizzera.",
      map=(10.5, 46.3, 5.6), start=(10, 40, 2.8), fills=[F("italy", "blue", 0, 0.6), F("switzerland", "red", "Svizzera", 0.55)],
      icons=[("❓", "regione italiana", (12.4, 43.2), 100)], sfx=[["riser", 0.05, -8], ["boom", "Svizzera", -8]])
    S("INTRO", "E un arcipelago, da solo, ne ospita più del Portogallo intero.",
      foto=["intro1", "intro2", "intro3", "intro4"], labels=[("T", "arcipelago", "PIÙ DEL PORTOGALLO", "red", (1500, 220), 76)])
    S("INTRO", "Oggi, numeri alla mano, vediamo le dieci regioni dell'Unione europea che ospitano più turisti, dalla decima alla prima.",
      map=(4, 44, 4.3), start=(10, 46, 5.4), fills=[F("italy", "blue", 0, 0.6)], pins_all=True,
      labels=[("T", "dieci regioni", "TOP 10 DEL TURISMO", "blue", (1500, 220), 90)], sfx=[["boom", "dieci regioni", -8]])
    S("INTRO", "Contiamo le notti passate dai turisti in alberghi, campeggi e case vacanza, secondo i dati Eurostat del 2024: per l'Italia coincidono con quelli dell'Istat.",
      foto=["venezia"], labels=[("T", "Eurostat", "EUROSTAT · DATI 2024", "blue", (1500, 220), 80)])
    S("INTRO", "E alla fine scopriamo anche quante italiane ci sono, tra le prime dieci.",
      map=(12.4, 42.6, 5.6), start=(4, 44, 4.6), fills=[F("italy", "blue", 0, 0.65)],
      icons=[("❓", "italiane", (12.6, 42.6), 110)], sfx=[["riser", "prime dieci", -8]])

    # 10 COMUNITAT VALENCIANA
    S("10", "Decimo posto, sulla costa orientale della Spagna: la Comunità Valenciana, con 53,7 milioni di notti.",
      map=(-0.6, 39.3, 6.9), start=(5, 44, 4.6), chapter=("Posizione 10", "Comunità Valenciana"),
      fills=[F("italy", "blue", 0, 0.5), F("valenciana", "red", 1.8, 0.55)],
      labels=[("T", "53,7", "53,7 MILIONI DI NOTTI", "red", (1500, 350), 76)], pins=["valencia"], sfx=[["coin", "53,7", -8]])
    S("10", "Il capoluogo è Valencia, la terza città della Spagna per abitanti, dopo Madrid e Barcellona.",
      map=(-0.37, 39.47, 11.6), start=(-0.6, 39.3, 8.0), street=True,
      labels=[("L", "Valencia", "VALENCIA", "valencia", -60, 46)], pins=["valencia"])
    S("10", "Qui c'è la Città delle Arti e delle Scienze, con i suoi edifici bianchi sull'acqua.",
      foto=["valencia"])
    S("10", "Spostandoci verso sud, lungo la costa, c'è Benidorm. Secondo Wikipedia è la città con più grattacieli per abitante del mondo.",
      map=(-0.13, 38.54, 11.4), start=(-0.4, 39.2, 7.6), street=True,
      labels=[("L", "Benidorm", "BENIDORM", "benidorm", -60, 46)], pins=["benidorm"])
    S("10", "Un muro di torri sul mare, costruito per chi arriva in vacanza.",
      foto=["benidorm"])

    # FUORI CLASSIFICA: LE ITALIANE
    S("10", "E qui poco più della metà delle notti è di turisti stranieri: 29,4 milioni su 53,7.",
      map=(-0.6, 39.2, 7.2), start=(-0.13, 38.54, 9.0), fills=[F("valenciana", "red", 0, 0.55)],
      labels=[("T", "29,4", "STRANIERI 29,4 MILIONI", "red", (1500, 220), 70)])
    S("FUORI", "Prima di salire, guardiamo chi è rimasto appena fuori. All'undicesimo posto c'è il Lazio, con 51,8 milioni di notti.",
      map=(12.6, 42.0, 6.9), start=(-0.4, 39.3, 4.8), fills=[F("italy", "blue", 0, 0.45), F("lazio", "orange", "Lazio", 0.6)],
      labels=[("T", "51,8", "11° LAZIO · 51,8 MILIONI", "orange", (1460, 220), 66)], pins=["roma"])
    S("FUORI", "Quasi tutte a Roma: secondo l'Istat, la capitale da sola ne conta 42,7 milioni. È il primo comune d'Italia per presenze turistiche.",
      foto=["roma"], labels=[("T", "42,7", "ROMA · 42,7 MILIONI", "blue", (1500, 220), 76)])
    S("FUORI", "Al dodicesimo posto la Toscana, con 46,2 milioni. E al tredicesimo la Lombardia, con 45,1.",
      map=(10.6, 44.6, 6.5), start=(12.6, 42.0, 6.6), fills=[F("italy", "blue", 0, 0.45), F("lazio", "tan", 0, 0.5),
      F("toscana", "orange", "Toscana", 0.6), F("lombardia", "orange", "Lombardia", 0.6)],
      labels=[("L", "Toscana", "12° TOSCANA 46,2", "firenze", 60, 38, True), ("L", "Lombardia", "13° LOMBARDIA 45,1", "milano", -60, 38, True)])
    S("FUORI", "In Toscana pesa Firenze, quarto comune d'Italia con 9,2 milioni di notti. E in Lombardia Milano, che con 14,1 milioni è seconda solo a Roma.",
      foto=["firenze", "milano"], labels=[("T", "9,2", "FIRENZE 9,2 · MILANO 14,1", "blue", (1460, 220), 64)])
    S("FUORI", "Il Lazio, una volta, era molto più indietro. Nel 2014 le notti erano 30,8 milioni: in dieci anni sono cresciute di due terzi.",
      vintage=(12.6, 42.0, 6.4, ["v_italy"]), year="2014",
      labels=[("Lv", "30,8", "LAZIO 2014: 30,8 MILIONI", (12.6, 42.3), 0, 52)])

    # 9 RHONE-ALPES
    S("9", "Torniamo alla classifica. Nono posto, appena oltre le Alpi: il Rodano-Alpi, in Francia, con 54,4 milioni di notti.",
      map=(5.8, 45.6, 6.9), start=(12.6, 42.0, 5.0), chapter=("Posizione 9", "Rodano-Alpi"),
      fills=[F("italy", "blue", 0, 0.5), F("valenciana", "tan", 0, 0.4), F("rhonealpes", "red", 2.0, 0.55)],
      labels=[("T", "54,4", "54,4 MILIONI DI NOTTI", "red", (1500, 350), 76)], pins=["lione"], sfx=[["coin", "54,4", -8]])
    S("9", "Oggi fa parte della regione Alvernia-Rodano-Alpi, ma nelle statistiche europee si conta ancora da sola. Il suo capoluogo è Lione.",
      map=(4.83, 45.76, 11.8), start=(5.4, 45.6, 8.0), street=True,
      labels=[("L", "Lione", "LIONE", "lione", -60, 46)], pins=["lione"])
    S("9", "E qui, al contrario delle isole spagnole, sette notti su dieci sono di turisti francesi.",
      map=(5.8, 45.6, 7.2), start=(4.83, 45.76, 9.0), fills=[F("rhonealpes", "red", 0, 0.55), F("italy", "blue", 0, 0.45)],
      labels=[("T", "sette notti", "70% FRANCESI", "red", (1500, 220), 80)])
    S("9", "E dal 1998 il sito storico di Lione è patrimonio dell'umanità Unesco.",
      foto=["lione"])
    S("9", "Poco più in là c'è il Monte Bianco, la montagna più alta delle Alpi, proprio sul confine tra noi e la Francia.",
      map=(6.88, 45.86, 9.6), start=(6.0, 45.7, 7.6), fills=[F("italy", "blue", 0, 0.4), F("rhonealpes", "red", 0, 0.4)],
      labels=[("L", "Monte Bianco", "MONTE BIANCO", "montebianco", -60, 44)], icons=[("🏔️", "Monte Bianco", (6.865, 45.832778), 80)])
    S("9", "Sotto la montagna passa il traforo del Monte Bianco: 11,6 chilometri, aperto nel 1965, da Courmayeur a Chamonix.",
      map=(6.9, 45.86, 10.4), start=(6.88, 45.86, 9.6), street=True,
      labels=[("T", "11,6", "TRAFORO · 11,6 KM", "blue", (1500, 220), 76), ("L", "Chamonix", "CHAMONIX", "chamonix", -60, 42)], pins=["traforo"])
    S("9", "E questa è la vista dall'Aiguille du Midi, sopra Chamonix: in fondo, la cima del Monte Bianco.",
      foto=["chamonix"])

    # 8 PACA
    S("8", "Ottavo posto, scendendo verso il mare: Provenza-Alpi-Costa Azzurra, con 56,6 milioni di notti.",
      map=(6.2, 43.9, 7.0), start=(6.0, 45.6, 6.4), chapter=("Posizione 8", "Provenza-Costa Azzurra"),
      fills=[F("italy", "blue", 0, 0.5), F("rhonealpes", "tan", 0, 0.4), F("paca", "red", 2.0, 0.55)],
      labels=[("T", "56,6", "56,6 MILIONI DI NOTTI", "red", (1500, 350), 76)], pins=["marsiglia"], sfx=[["coin", "56,6", -8]])
    S("8", "È la regione di Marsiglia, di Cannes e di Nizza, a pochi chilometri dalla Liguria.",
      map=(7.0, 43.75, 8.6), start=(6.2, 43.9, 7.2), fills=[F("italy", "blue", 0, 0.45)],
      labels=[("L", "Nizza", "NIZZA", "nizza", -60, 44), ("L", "Marsiglia", "MARSIGLIA", "marsiglia", -60, 44)], pins=["nizza", "marsiglia"])
    S("8", "Qui siamo sulla Promenade des Anglais, il lungomare di Nizza.",
      foto=["nizza"])
    S("8", "Anche qui il turismo parla soprattutto francese: due notti su tre sono di turisti del posto.",
      map=(6.2, 43.95, 7.3), start=(7.0, 43.75, 8.4), fills=[F("paca", "red", 0, 0.55), F("italy", "blue", 0, 0.45)],
      labels=[("T", "due notti", "67% FRANCESI", "red", (1500, 220), 80)])
    S("8", "E Nizza, una volta, era dei Savoia. Con il Trattato di Torino del 1860 la contea di Nizza passò alla Francia.",
      vintage=(7.4, 44.2, 7.0, ["v_italy", "v_france"]), year="1860",
      labels=[("Lv", "Nizza", "CONTEA DI NIZZA", (7.27, 43.85), -50, 52)])
    S("8", "E proprio a Nizza, nel 1807, era nato Giuseppe Garibaldi.",
      map=(7.27, 43.70, 12.4), start=(7.3, 43.8, 9.0), street=True,
      labels=[("L", "Garibaldi", "NIZZA · GARIBALDI 1807", "nizza", -60, 42)], pins=["nizza"])

    # 7 VENETO
    S("7", "Settimo posto. Ed eccoci in Italia: il Veneto, con 73,5 milioni di notti. È la prima regione italiana della classifica.",
      map=(12.0, 45.65, 7.4), start=(7.3, 43.8, 5.6), chapter=("Posizione 7", "Veneto"),
      fills=[F("paca", "tan", 0, 0.4), F("italy", "blue", 0, 0.4), F("veneto", "blue", 2.0, 0.75)],
      labels=[("T", "73,5", "73,5 MILIONI DI NOTTI", "blue", (1500, 350), 80)], pins=["venezia"], sfx=[["boom", "73,5", -7]])
    S("7", "È la regione che, da sola, supera la Svizzera intera: 73,5 milioni di notti contro 60,1.",
      map=(10.5, 46.3, 6.3), start=(12.0, 45.65, 7.0), fills=[F("veneto", "blue", 0, 0.75), F("switzerland", "red", 0.6, 0.5)],
      labels=[("T", "60,1", "SVIZZERA 60,1", "red", (1500, 220), 76)])
    S("7", "E sette notti su dieci sono di turisti stranieri.",
      foto=["garda"], labels=[("T", "sette notti", "70% STRANIERI", "blue", (1500, 220), 80)])
    S("7", "Una volta erano meno: nel 2014 le notti in Veneto erano 61,9 milioni. Oggi, invece, sono quasi dodici milioni in più.",
      vintage=(12.0, 45.65, 7.0, ["v_italy"]), year="2014",
      labels=[("Lv", "61,9", "VENETO 2014: 61,9 MILIONI", (11.9, 45.75), 0, 50)])
    S("7", "Secondo l'Istat, Venezia è il terzo comune d'Italia per presenze, dopo Roma e Milano: 13,3 milioni di notti in un anno.",
      map=(12.33, 45.44, 12.2), start=(12.2, 45.5, 9.4), street=True,
      labels=[("L", "Venezia", "VENEZIA", "venezia", -60, 46), ("T", "13,3", "13,3 MILIONI DI NOTTI", "blue", (1500, 220), 72)], pins=["venezia"])
    S("7", "Venezia e la sua laguna sono patrimonio dell'umanità Unesco.",
      foto=["venezia2"])
    S("7", "Ma la sorpresa è poco più in alto, sulla costa. Tra i primi dieci comuni d'Italia per presenze, cinque sono veneti.",
      map=(12.75, 45.55, 9.2), start=(12.33, 45.44, 11.0), fills=[F("veneto", "blue", 0, 0.45)],
      labels=[("T", "cinque", "5 NELLA TOP 10 D'ITALIA", "blue", (1500, 220), 70)], icons=[("🏖️", "costa", (12.9, 45.45), 90)])
    S("7", "Oltre a Venezia, ci sono Cavallino-Treporti, San Michele al Tagliamento, cioè Bibione, Jesolo e Caorle.",
      map=(12.75, 45.55, 9.6), fills=[F("veneto", "blue", 0, 0.45)],
      labels=[("L", "Cavallino", "CAVALLINO-TREPORTI", "cavallino", 50, 34), ("L", "Bibione", "BIBIONE", "bibione", -50, 36),
              ("L", "Jesolo", "JESOLO", "jesolo", -50, 36), ("L", "Caorle", "CAORLE", "caorle", -50, 34)],
      pins=["cavallino", "bibione", "jesolo"])
    S("7", "Spiagge lunghe, campeggi e villaggi sul mare: a Cavallino-Treporti, per esempio, sulla costa ci sono soprattutto campeggi.",
      foto=["jesolo"])

    # 6 BALEARI
    S("6", "Sesto posto, nel Mediterraneo: le isole Baleari, con 73,8 milioni di notti.",
      map=(2.9, 39.5, 7.4), start=(12.0, 45.0, 5.0), chapter=("Posizione 6", "Isole Baleari"),
      fills=[F("italy", "blue", 0, 0.5), F("veneto", "tan", 0, 0.4), F("baleari", "red", 2.0, 0.6)],
      labels=[("T", "73,8", "73,8 MILIONI DI NOTTI", "red", (1500, 350), 76)], pins=["palma"], sfx=[["coin", "73,8", -8]])
    S("6", "Il Veneto è rimasto dietro per appena 370 mila notti. Una differenza piccolissima.",
      map=(7.5, 42.5, 5.6), start=(2.9, 39.5, 6.6), fills=[F("baleari", "red", 0, 0.6), F("veneto", "blue", 0, 0.7)],
      labels=[("T", "370 mila", "DIFFERENZA: 0,37 MILIONI", "orange", (1500, 220), 66)])
    S("6", "Le isole principali sono quattro: Maiorca, Minorca, Ibiza e Formentera.",
      map=(2.9, 39.5, 7.6), fills=[F("baleari", "red", 0, 0.55)],
      labels=[("L", "Maiorca", "MAIORCA", (2.95, 39.62), -50, 40), ("L", "Minorca", "MINORCA", (4.1, 39.95), -50, 38),
              ("L", "Ibiza", "IBIZA", (1.43, 38.98), -50, 38), ("L", "Formentera", "FORMENTERA", (1.45, 38.7), 50, 34)])
    S("6", "Il capoluogo è Palma di Maiorca, con la sua cattedrale sul mare.",
      foto=["palma"])
    S("6", "Qui le notti dei turisti sono sessanta per ogni abitante. In Veneto sono quindici.",
      map=(2.9, 39.6, 7.9), start=(2.9, 39.5, 7.6), fills=[F("baleari", "red", 0, 0.55)],
      labels=[("T", "sessanta", "60 NOTTI PER ABITANTE", "red", (1500, 220), 72), ("T", "quindici", "VENETO: 15", "blue", (1500, 340), 66)])
    S("6", "E nove notti su dieci, alle Baleari, sono di turisti stranieri.",
      foto=["ibiza"], labels=[("T", "nove notti", "90% STRANIERI", "red", (1500, 220), 80)])

    # 5 ANDALUSIA
    S("5", "Quinto posto, nel sud della Spagna: l'Andalusia, con 77,3 milioni di notti.",
      map=(-4.6, 37.4, 6.6), start=(2.9, 39.5, 5.6), chapter=("Posizione 5", "Andalusia"),
      fills=[F("italy", "blue", 0, 0.5), F("baleari", "tan", 0, 0.4), F("andalusia", "red", 2.0, 0.55)],
      labels=[("T", "77,3", "77,3 MILIONI DI NOTTI", "red", (1500, 350), 76)], pins=["granada"], sfx=[["coin", "77,3", -8]])
    S("5", "Qui il turismo si divide quasi a metà: quarantadue milioni di notti sono di stranieri, trentacinque di spagnoli.",
      map=(-4.6, 37.5, 6.9), fills=[F("andalusia", "red", 0, 0.55)],
      labels=[("T", "quarantadue", "STRANIERI 42 MILIONI", "red", (1500, 220), 66), ("T", "trentacinque", "SPAGNOLI 35 MILIONI", "orange", (1500, 340), 66)])
    S("5", "Sulla cartina, poco più a est, c'è Granada.",
      map=(-3.59, 37.18, 12.0), start=(-4.0, 37.3, 8.0), street=True,
      labels=[("L", "Granada", "GRANADA", "granada", -60, 46)], pins=["granada"])
    S("5", "E a Granada c'è l'Alhambra, l'antica reggia dei sovrani arabi di Granada, patrimonio dell'umanità Unesco dal 1984.",
      foto=["alhambra"], labels=[("T", "1984", "UNESCO 1984", "red", (1500, 220), 80)])
    S("5", "E poi c'è la costa, con Malaga e le spiagge della Costa del Sol.",
      foto=["malaga"])

    # 4 ILE-DE-FRANCE
    S("4", "Quarto posto, e qui cambia tutto: niente mare, ma una capitale. È l'Île-de-France, la regione di Parigi, con 83,7 milioni di notti.",
      map=(2.45, 48.75, 8.0), start=(-4.0, 40.0, 4.8), chapter=("Posizione 4", "Île-de-France"),
      fills=[F("italy", "blue", 0, 0.5), F("andalusia", "tan", 0, 0.4), F("idf", "red", 2.2, 0.55)],
      labels=[("T", "83,7", "83,7 MILIONI DI NOTTI", "red", (1500, 350), 76)], pins=["parigi"], sfx=[["coin", "83,7", -8]])
    S("4", "Tra le prime dieci è l'unica regione senza una spiaggia.",
      map=(2.4, 47.5, 5.4), start=(2.45, 48.75, 7.4), fills=[F("idf", "red", 0, 0.6), F("italy", "blue", 0, 0.5)],
      icons=[("🏙️", "spiaggia", (2.35, 48.86), 100)])
    S("4", "Il simbolo è la Torre Eiffel, completata nel 1889 per l'Esposizione universale.",
      foto=["eiffel"], labels=[("T", "1889", "TORRE EIFFEL · 1889", "red", (1500, 220), 74)])
    S("4", "E poco fuori Parigi, sulla cartina, c'è la reggia di Versailles.",
      map=(2.2, 48.83, 11.0), start=(2.35, 48.86, 12.0), street=True,
      labels=[("L", "Versailles", "VERSAILLES", "versailles", -60, 44), ("L", "Parigi", "PARIGI", "parigi", -60, 44)], pins=["versailles", "parigi"])
    S("4", "La reggia dei re di Francia, con i suoi giardini.",
      foto=["versailles"])
    S("4", "Nel 2024 qui si sono svolte le Olimpiadi. E metà delle notti, più o meno, sono di turisti francesi.",
      map=(2.35, 48.86, 9.4), start=(2.2, 48.83, 10.6), fills=[F("idf", "red", 0, 0.5)],
      icons=[("🏅", "Olimpiadi", (2.36, 48.92), 100)])

    # 3 CROAZIA ADRIATICA
    S("3", "E siamo al podio. Terzo posto, sull'altra sponda dell'Adriatico: la Croazia adriatica, con 88,4 milioni di notti.",
      map=(16.0, 44.0, 6.6), start=(2.35, 48.86, 5.0), chapter=("Posizione 3", "Croazia adriatica"),
      fills=[F("italy", "blue", 0, 0.5), F("idf", "tan", 0, 0.4), F("hr_adriatica", "red", 2.2, 0.6)],
      labels=[("T", "88,4", "88,4 MILIONI DI NOTTI", "red", (1500, 350), 76)], pins=["spalato"], sfx=[["coin", "88,4", -8]])
    S("3", "È tutta la costa croata, dall'Istria fino a Dubrovnik, con le sue isole.",
      map=(16.2, 44.1, 6.9), fills=[F("hr_adriatica", "red", 0, 0.6), F("italy", "blue", 0, 0.5)],
      labels=[("L", "Istria", "ISTRIA", (13.85, 45.25), -40, 40), ("L", "Dubrovnik", "DUBROVNIK", "dubrovnik", -60, 42)], pins=["dubrovnik"])
    S("3", "Quasi tutto il turismo croato è qui: 88,4 milioni di notti su 93,6 di tutto il Paese.",
      map=(16.4, 44.6, 6.4), start=(16.2, 44.1, 6.9), fills=[F("croatia", "tan", 0, 0.45), F("hr_adriatica", "red", 0.4, 0.6)],
      labels=[("T", "93,6", "94% DEL TURISMO CROATO", "red", (1500, 220), 70)])
    S("3", "Qui vive poco più di un milione e trecentomila persone. E le notti dei turisti sono sessantotto per ogni abitante.",
      map=(16.0, 44.0, 6.9), fills=[F("hr_adriatica", "red", 0, 0.6)],
      labels=[("T", "sessantotto", "68 NOTTI PER ABITANTE", "red", (1500, 220), 72)])
    S("3", "Una volta erano molte meno: nel 2014 erano 63 milioni. In dieci anni sono cresciute del 40 per cento.",
      map=(16.0, 44.0, 6.6), start=(16.0, 44.0, 6.9), fills=[F("hr_adriatica", "red", 0, 0.6)],
      labels=[("T", "63 milioni", "2014: 63,3 MILIONI", "orange", (1500, 220), 70), ("T", "40 per cento", "+40% IN 10 ANNI", "red", (1500, 340), 70)])
    S("3", "E qui l'Italia è di casa. Spalato, per quasi quattro secoli, fu della Repubblica di Venezia, fino al 1797.",
      vintage=(15.5, 44.2, 6.4, ["v_italy", "v_croatia", "v_slovenia", "v_bosnia", "v_austria", "v_switzerland", "v_france"]), year="1797",
      labels=[("Lv", "Spalato", "SPALATO", (16.43, 43.5), -50, 52), ("Lv", "Venezia", "VENEZIA", (12.33, 45.44), -50, 52)])
    S("3", "E il suo cuore è il Palazzo di Diocleziano, costruito dall'imperatore romano tra il 293 e il 305.",
      foto=["spalato"])
    S("3", "Più a sud, Dubrovnik, l'antica Ragusa, è patrimonio dell'umanità Unesco dal 1979.",
      foto=["dubrovnik"], labels=[("T", "1979", "UNESCO 1979", "red", (1500, 220), 80)])

    # 2 CATALOGNA
    S("2", "Secondo posto: la Catalogna, con 88,7 milioni di notti.",
      map=(1.6, 41.8, 7.0), start=(16.0, 43.5, 5.0), chapter=("Posizione 2", "Catalogna"),
      fills=[F("italy", "blue", 0, 0.5), F("hr_adriatica", "tan", 0, 0.4), F("catalogna", "red", 2.0, 0.55)],
      labels=[("T", "88,7", "88,7 MILIONI DI NOTTI", "red", (1500, 350), 76)], pins=["barcellona"], sfx=[["coin", "88,7", -8]])
    S("2", "Alla Croazia mancano meno di trecentomila notti per superarla: un testa a testa.",
      map=(9.0, 43.0, 5.2), start=(1.6, 41.8, 6.4), fills=[F("catalogna", "red", 0, 0.6), F("hr_adriatica", "red", 0, 0.6), F("italy", "blue", 0, 0.5)],
      labels=[("T", "trecentomila", "DIFFERENZA: 0,29 MILIONI", "orange", (1500, 220), 66)])
    S("2", "Il cuore è Barcellona. E il suo simbolo è la Sagrada Família di Gaudí, cominciata nel 1882.",
      map=(2.174, 41.404, 13.2), start=(2.17, 41.39, 11.0), street=True,
      labels=[("L", "Sagrada", "SAGRADA FAMÍLIA", "sagrada", -60, 42), ("T", "1882", "INIZIO LAVORI 1882", "red", (1500, 220), 70)], pins=["sagrada"])
    S("2", "Una basilica che si costruisce da più di centoquarant'anni.",
      foto=["sagrada"])
    S("2", "E poco più in alto, sulla cartina, verso la Francia, c'è la Costa Brava.",
      foto=["costabrava"])
    S("2", "Qui due notti su tre sono di turisti stranieri: 58,5 milioni su 88,7.",
      map=(1.6, 41.8, 7.2), start=(2.4, 41.6, 8.4), fills=[F("catalogna", "red", 0, 0.55)],
      labels=[("T", "58,5", "STRANIERI 58,5 MILIONI", "red", (1500, 220), 70)])

    # 1 CANARIE
    S("1", "E siamo al primo posto. Per trovarlo dobbiamo lasciare il Mediterraneo e scendere nell'oceano Atlantico, davanti alle coste dell'Africa.",
      map=(-12.0, 31.0, 5.2), start=(1.6, 41.8, 5.4), icons=[("❓", "primo posto", (-15.5, 28.3), 110)], sfx=[["riser", 0.3, -8]])
    S("1", "Primo posto: le isole Canarie, con 99,5 milioni di notti. Quasi cento milioni.",
      map=(-15.6, 28.4, 7.3), start=(-12.0, 31.0, 5.4), chapter=("Posizione 1", "Isole Canarie"),
      fills=[F("catalogna", "tan", 0, 0.4), F("canarie", "red", 2.0, 0.65)],
      labels=[("T", "99,5", "99,5 MILIONI DI NOTTI", "red", (1500, 350), 84)], pins=["laspalmas"], sfx=[["boom", "99,5", -6], ["coin", "cento milioni", -8]])
    S("1", "È l'arcipelago di cui parlavamo all'inizio: da solo ospita più notti di turisti del Portogallo intero, che si ferma a 88,1 milioni.",
      map=(-12.0, 34.0, 4.8), start=(-15.6, 28.4, 6.8), fills=[F("canarie", "red", 0, 0.65), F("portugal", "orange", "Portogallo", 0.55)],
      labels=[("T", "88,1", "PORTOGALLO 88,1", "orange", (1500, 220), 72)], pins=["lisbona"])
    S("1", "Sono sette isole maggiori, tutte di origine vulcanica. La più vicina all'Africa, Fuerteventura, è a circa novantacinque chilometri dalla costa.",
      map=(-15.5, 28.5, 7.2), start=(-15.6, 28.4, 7.6), fills=[F("canarie", "red", 0, 0.6)],
      labels=[("L", "Fuerteventura", "FUERTEVENTURA", "fuerteventura", -50, 38), ("L", "novantacinque", "≈ 95 KM DALL'AFRICA", (-13.2, 28.0), 50, 36, True)])
    S("1", "E su Tenerife c'è il Teide, 3.715 metri: è la vetta più alta della Spagna.",
      map=(-16.64, 28.27, 10.4), start=(-16.3, 28.3, 8.6), labels=[("L", "Teide", "TEIDE 3.715 M", "teide", -60, 44)],
      icons=[("🌋", "Teide", (-16.643611, 28.272639), 90)])
    S("1", "Un vulcano che si vede da quasi tutta l'isola.",
      foto=["teide"])
    S("1", "La forza delle Canarie è il clima: sono più o meno alla latitudine della Florida, e qui si va in vacanza tutto l'anno, anche d'inverno.",
      foto=["laspalmas"])
    S("1", "I capoluoghi sono due. Uno è Santa Cruz, su Tenerife. L'altro è Las Palmas, sull'isola di Gran Canaria.",
      map=(-15.43, 28.12, 11.6), start=(-15.5, 28.0, 9.0), street=True,
      labels=[("L", "Las Palmas", "LAS PALMAS", "laspalmas", -60, 46)], pins=["laspalmas"])
    S("1", "E nove notti su dieci, anche qui, sono di turisti stranieri: 87 milioni su 99,5.",
      map=(-15.6, 28.4, 7.4), start=(-15.43, 28.12, 9.0), fills=[F("canarie", "red", 0, 0.6)],
      labels=[("T", "87 milioni", "STRANIERI 87 MILIONI", "red", (1500, 220), 72)])
    S("1", "E non è una novità: già nel 2014 le Canarie erano al primo posto, con 94,3 milioni di notti.",
      map=(-15.6, 28.4, 7.0), start=(-15.6, 28.4, 7.4), fills=[F("canarie", "red", 0, 0.6)],
      labels=[("T", "2014", "2014: 94,3 MILIONI", "orange", (1500, 220), 72)], icons=[("🏆", "primo posto", (-16.6, 28.9), 90)])
    S("1", "C'è un solo posto, nei dati Eurostat, con ancora più notti: la zona di Antalya, in Turchia, con 101,4 milioni. Ma è fuori dall'Unione europea, e sulla sponda asiatica.",
      map=(18.0, 38.0, 3.9), start=(-15.6, 28.4, 4.2), fills=[F("italy", "blue", 0, 0.5), F("turkey", "tan", 0.5, 0.4)],
      labels=[("L", "Antalya", "ANTALYA 101,4", "antalya", -50, 40, True)], pins=["antalya"])

    # CHIUSURA
    S("CHIUSURA", "Numeri alla mano, la Spagna mette cinque regioni tra le prime dieci, la Francia tre, la Croazia una. E l'Italia una sola: il Veneto.",
      map=(4, 42, 4.3), start=(18.0, 38.0, 3.9), fills=[F("canarie", "red", 0, 0.55), F("catalogna", "red", 0, 0.55), F("andalusia", "red", 0, 0.55),
      F("baleari", "red", 0, 0.55), F("valenciana", "red", 0, 0.55), F("idf", "orange", 0.5, 0.55), F("paca", "orange", 0.5, 0.55),
      F("rhonealpes", "orange", 0.5, 0.55), F("hr_adriatica", "orange", 0.5, 0.55), F("veneto", "blue", "Veneto", 0.8)],
      labels=[("T", "Veneto", "ITALIA: 1 SU 10", "blue", (1500, 220), 76)])
    S("CHIUSURA", "Ma il nostro Paese, tutto insieme, è secondo nell'Unione: 466 milioni di notti, dietro la Spagna e davanti alla Francia.",
      map=(6, 44, 4.5), start=(4, 42, 4.3), fills=[F("italy", "blue", 0, 0.75), F("spain", "red", "Spagna", 0.5), F("france", "orange", "Francia", 0.5)],
      labels=[("T", "466", "ITALIA 466 MILIONI", "blue", (1500, 220), 72)], sfx=[["boom", "466", -8]])
    S("CHIUSURA", "Da noi i turisti si dividono tra tante regioni, da Nord a Sud. E la provincia di Bolzano, con sessantanove notti per abitante, è la terza regione dell'Unione europea per turisti in rapporto agli abitanti.",
      foto=["dolomiti"], labels=[("T", "sessantanove", "BOLZANO: 69 PER ABITANTE", "blue", (1460, 220), 62)])
    S("CHIUSURA", "E tu, quale regione italiana pensi che entrerà presto tra le prime dieci? Scrivilo nei commenti. E se ti piace scoprire l'Italia e il mondo mappa per mappa, iscriviti al canale.",
      foto=["chiusura1", "chiusura2", "chiusura3", "chiusura4"])
    S("CHIUSURA", "Ci vediamo alla prossima classifica.", map=(12.4, 42.2, 5.6), fills=[F("italy", "blue", 0, 0.5)], fine=True)
