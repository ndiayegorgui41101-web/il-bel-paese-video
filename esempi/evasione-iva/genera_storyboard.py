#!/usr/bin/env python3
"""Copione (copione.md) -> storyboard.json per geo_video.py.
Una scena = 1-2 frasi. Ogni posizione: prima scena mappa con capitolo, poi foto e mappe alternate (foto in ogni sezione).
Uso: python3 genera_storyboard.py  (dalla cartella del lavoro)"""
import json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "sistema"))
from numeri_it import tts

QUI = os.path.dirname(os.path.abspath(__file__))
COP = open(os.path.join(QUI, "copione.md"), encoding="utf-8").read()
FOTO = json.load(open(os.path.join(QUI, "scelta_foto.json"), encoding="utf-8"))  # sezione -> [[cartella, "NN", tag, focus_x, focus_y]]

# punto etichetta (dentro il poligono principale, calcolato dai confini Natural Earth) e zoom per ogni Paese
P = {"Svezia": ("Sweden", 15.5, 61.0, 4.9), "Danimarca": ("Denmark", 9.5, 56.1, 6.6), "Belgio": ("Belgium", 4.6, 50.6, 7.5),
     "Paesi Bassi": ("Netherlands", 5.5, 52.2, 7.3), "Spagna": ("Spain", -3.5, 40.0, 5.7), "Romania": ("Romania", 24.9, 45.9, 6.3),
     "Polonia": ("Poland", 19.2, 52.0, 6.0), "Francia": ("France", 2.4, 46.6, 5.6), "Italia": ("Italy", 12.6, 42.4, 5.7),
     "Germania": ("Germany", 10.4, 51.1, 5.9)}
EUROPA = (12.0, 49.0, 4.5)


def sezioni():
    corpo = COP.split("## INTRO", 1)[1].split("## Controllo dei fatti")[0]
    parti = re.split(r"^## ", "INTRO" + corpo, flags=re.M)
    out = []
    for p in parti:
        righe = p.strip().split("\n")
        titolo = righe[0].strip()
        testo = "\n".join(r for r in righe[1:] if not r.startswith("[VISIVO") and r.strip() != "---")
        frasi = re.split(r"(?<=[.?!])\s+(?=[A-ZÈÉ])", " ".join(testo.split()))
        if titolo == "INTRO":  # intro veloce: una frase per scena, "E l'Italia?" insieme alla frase dopo
            scene = []
            for f in frasi:
                if scene and scene[-1].endswith("Italia?"):
                    scene[-1] += " " + f
                else:
                    scene.append(f)
            out.append({"titolo": titolo, "pos": None, "paese": None, "scene": scene})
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
        out.append({"titolo": titolo, "pos": int(m.group(1)) if m else None, "paese": m.group(2).title() if m else None,
                    "scene": scene})
    return out


def etichetta(frase):
    """Il numero chiave della frase, per l'etichetta sulla mappa. L'anno si aggiunge solo se si riferisce
    davvero a quel numero: prima del numero nella stessa frase ("Nel 2019 ... il 19,3%") o subito dopo ("il 16% del 2023")."""
    m = re.search(r"(\d+(?:,\d+)?)\s*(%|miliardi)", frase)
    if not m:
        return None
    v = m.group(1) + ("%" if m.group(2) == "%" else " MILIARDI")
    prima = frase[:m.start()]
    if re.search(r"aliquota[^.]{0,80}$", prima):
        return "ALIQUOTA " + v
    if re.search(r"sommati", frase):
        return "POSIZIONI 6–10: MENO DI " + v.replace("MILIARDI", "MLD")
    if re.search(r"(?:dovuta|pagare)[^.]{0,60}$", prima):
        if re.search(r"cresciut[ao][^.]{0,20}$", prima):  # un aumento, non un totale
            rif = re.search(r"rispetto al\s+(20\d\d)", frase[m.end():])
            return "IVA DOVUTA +" + v + (" DAL " + rif.group(1) if rif else "")
        return "IVA DOVUTA " + v
    dopo = re.match(r"\s*(?:%|miliardi)?[^.;]{0,25}?\bdel\s+(20\d\d)", frase[m.end():])
    anni = list(re.finditer(r"\b(?:nel|Nel)\s+(20\d\d)", prima))
    anno = dopo.group(1) if dopo else (anni[-1].group(1) if anni and "." not in prima[anni[-1].end():].rstrip(". ") else None)
    return (anno + " · " if anno else "") + v


CAPITALI = [(12.483, 41.893), (2.352, 48.857), (13.405, 52.52), (-3.704, 40.417), (21.012, 52.23), (26.103, 44.433),
            (18.069, 59.329), (4.357, 50.847), (4.89, 52.373), (12.568, 55.676)]  # Wikipedia


def durata(i, testo):
    """Durata della scena i (1-based): dall'audio se c'è, altrimenti stima a 143 parole al minuto."""
    f = os.path.join(QUI, "audio", f"s{i:03d}.mp3")
    if os.path.exists(f):
        import subprocess
        return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                    capture_output=True, text=True).stdout)
    return len(testo.split()) / 143 * 60


def quando(testo, parola, dur):
    """Istante approssimato in cui la voce dice 'parola' (proporzione dei caratteri del testo)."""
    i = testo.find(parola)
    return round(max(0.2, dur * i / max(len(testo), 1)), 2) if i >= 0 else 0.5


def foto(d, n, tag=None, fx=0.5, fy=0.5, motion="in"):
    cr = [c for c in json.load(open(os.path.join(QUI, "foto", d, "crediti.json"))) if c["file"].endswith(f"/{n}.jpg")][0]
    x = {"photo": f"foto/{d}/{n}.jpg", "focus": [fx, fy], "motion": motion,
         "credit": f"Foto: {cr['author']} / Wikimedia Commons, {cr['license']} ({cr['url']})"}
    if tag:
        x["tag"] = tag
    return x


def intro(frasi):
    """Intro "fast pace" (Khadim 29/11): tagli ogni 1-2 s, montaggi di foto vere, animazioni sulla mappa, solo l'Italia in blu."""
    S = []
    for k, f in enumerate(frasi):
        sc = {"text": f, "tts": tts(f)}
        d = durata(len(S) + 1, sc["tts"])
        it = [{"geom": "italy", "color": "blue", "at": 0, "alpha": 0.5}]
        if k == 0:  # dallo spazio all'Europa, l'Italia si accende, monete sulle capitali
            sc.update({"style": "satellite", "camera": [[0, 16.0, 48.0, 3.3], [0.05, 12.0, 49.0, 4.5, 1.3]],
                       "fills": [{"geom": "italy", "color": "blue", "at": 1.2, "alpha": 0.55}],
                       "icons": [{"at": round(1.6 + 0.22 * j, 2), "emoji": "🪙", "lonlat": list(c), "size": 84} for j, c in enumerate(CAPITALI)],
                       "rings": [{"at": 1.3, "lonlat": [12.483, 41.893], "r": 46, "pulse": True}]})
        elif "Commissione" in f:  # montaggio della Commissione + numero che esplode
            sc.update({"style": "photo", "photos": [foto("berlaymont", "01", "Commissione europea, Bruxelles", motion="in"),
                                                    foto("berlaymont", "03", motion="out"),
                                                    foto("grandplace", "03", "Bruxelles", motion="out"),
                                                    foto("berlaymont", "02", motion="in")],
                       "labels": [{"at": quando(f, "128", d), "text": "128 MILIARDI DI €", "tag": True, "bg": "red", "xy": [960, 430], "size": 112},
                                  {"at": quando(f, "evasione", d), "text": "EVASIONE · FRODI", "tag": True, "bg": "blue", "xy": [960, 600], "size": 56},
                                  {"at": quando(f, "errori", d), "text": "ERRORI · FALLIMENTI", "tag": True, "bg": "blue", "xy": [960, 690], "size": 56}],
                       "sfx": [[quando(f, "128", d), "boom", -6], [quando(f, "128", d) + 0.1, "coin", -6]]})
        elif "2021" in f:
            sc.update({"style": "satellite", "camera": [[0, 12.0, 49.0, 4.5], [0.05, 11.0, 48.5, 4.75, 0.8]], "fills": it,
                       "labels": [{"at": quando(f, "83", d), "text": "2021 · 83 MILIARDI", "tag": True, "bg": "blue", "xy": [1440, 250], "size": 78}],
                       "sfx": [[quando(f, "83", d), "ding", -6]]})
        elif "quarantacinque" in f:
            sc.update({"style": "satellite", "camera": [[0, 11.0, 48.5, 4.75], [0.05, 12.5, 47.5, 5.05, 1.0]], "fills": it,
                       "labels": [{"at": quando(f, "quarantacinque", d), "text": "+45 MILIARDI IN 2 ANNI", "tag": True, "bg": "red", "xy": [960, 420], "size": 96}],
                       "sfx": [[0.1, "riser", -8], [quando(f, "quarantacinque", d), "boom", -6]]})
        elif "dieci Paesi" in f:  # cinque città d'Europa, una al secondo
            sc.update({"style": "photo", "photos": [foto("stoccolma", "03", "Stoccolma"), foto("parigi", "02", "Parigi", motion="out"),
                                                    foto("berlino", "03", "Berlino", motion="out"), foto("madrid", "03", "Madrid", motion="in"),
                                                    foto("amsterdam", "03", "Amsterdam")],
                       "labels": [{"at": quando(f, "dieci", d), "text": "10 PAESI · IN EURO", "tag": True, "bg": "red", "xy": [1480, 230], "size": 70}]})
        else:  # "E l'Italia?": zoom veloce sull'Italia blu
            sc.update({"style": "satellite", "camera": [[0, 12.5, 47.5, 5.05], [0.05, 12.6, 42.4, 5.6, 0.9]],
                       "fills": [{"geom": "italy", "color": "blue", "at": 0, "alpha": 0.5}, {"geom": "italy", "color": "blue", "at": 0.9, "alpha": 0.3}],
                       "icons": [{"at": 0.9, "emoji": "❓", "lonlat": [15.8, 44.6], "size": 120}],
                       "rings": [{"at": 1.0, "lonlat": [12.483, 41.893], "r": 60, "pulse": True}],
                       "labels": [{"at": 1.0, "text": "ITALIA", "lonlat": [12.6, 42.4], "size": 84}]})
        sc.setdefault("fills", [])
        S.append(sc)
    return S


def main():
    geoms = {"italy": {"country": "Italy"}, "europe": {"file": "europe_parts.geojson", "parts": True}}
    for nome, (ne, *_r) in P.items():
        geoms[nome.lower().replace(" ", "_")] = {"country": ne}
    for ne in ("Malta", "Austria", "Finland", "Cyprus"):
        geoms[ne.lower()] = {"country": ne}
    S = []
    cam = EUROPA
    for sez in sezioni():
        if sez["titolo"] == "INTRO":
            S += intro(sez["scene"])
            cam = (12.6, 42.4, 5.6)
            continue
        foto = FOTO.get(sez["paese"] or sez["titolo"], [])
        fi = 0
        paese = sez["paese"]
        for j, frase in enumerate(sez["scene"]):
            sc = {"text": frase, "tts": tts(frase)}
            usa_foto = foto and (j % 2 == 1) and not (paese is None and sez["titolo"].startswith("E IN") and j == len(sez["scene"]) - 1)
            if usa_foto:
                d, n, tag, fx, fy = foto[fi % len(foto)]; fi += 1
                cr = [c for c in json.load(open(os.path.join(QUI, "foto", d, "crediti.json"))) if c["file"].endswith(f"/{n}.jpg")][0]
                sc.update({"style": "photo", "photo": f"foto/{d}/{n}.jpg", "motion": ["in", "out"][len(S) % 2]  # Khadim: zoom in/out, non scorrimento,
                           "focus": [fx, fy], "tag": tag,
                           "credit": f"Foto: {cr['author']} / Wikimedia Commons, {cr['license']} ({cr['url']})"})
                lab = etichetta(frase)
                if lab:
                    sc["labels"] = [{"at": 0.8, "text": lab, "tag": True, "bg": "red", "xy": [1500, 300], "size": 72}]
                    sc["sfx"] = [[0.8, "ding", -8]]
                S.append(sc); continue
            sc["style"] = "satellite"
            fills = [{"geom": "italy", "color": "blue", "at": 0, "alpha": 0.45}]
            labels = []
            if paese:
                ne, lon, lat, z = P[paese]
                g = paese.lower().replace(" ", "_")
                if paese == "Italia":
                    fills = [{"geom": "italy", "color": "blue", "at": 0, "alpha": 0.45},
                             {"geom": "italy", "color": "blue", "at": 0.9, "alpha": 0.35}]
                else:
                    fills.append({"geom": g, "color": "red", "at": 0.6 if j == 0 else 0, "alpha": 0.55})
                if paese == "Germania" and j > 0:
                    lon, lat, z = 11.3, 47.5, 5.0  # Germania e Italia insieme
                    fills.append({"geom": "germania", "color": "red", "at": 0, "alpha": 0.55})
                dz = 0.15 * (j % 3)
                tgt = (lon + (0.4 if j % 2 else -0.4) * (j > 0), lat, z + dz)
                sc["camera"] = [[0, *cam], [0.1, *tgt, 1.6 if j == 0 else 1.2]]
                cam = tgt
                if j == 0:
                    sc["chapter"] = f"Posizione {sez['pos']}"; sc["chapter_sub"] = paese
                    labels.append({"at": 3.1, "text": paese.upper(), "lonlat": [P[paese][1], P[paese][2]], "size": 70})
                lab = etichetta(frase)
                if lab:
                    labels.append({"at": 3.4 if j == 0 else 0.9, "text": lab, "tag": True,
                                   "bg": "blue" if paese == "Italia" else "red", "xy": [1480, 250], "size": 74})
            else:
                # intro e finale: Europa intera
                tgt = (EUROPA[0] + 0.5 * (j % 2), EUROPA[1] - 0.5 * (j % 3), EUROPA[2] + 0.1 * j)
                sc["camera"] = [[0, *cam], [0.1, *tgt, 2.0]]
                cam = tgt
                lab = etichetta(frase)
                if sez["titolo"] == "INTRO" and lab:
                    labels.append({"at": 1.0, "text": lab.replace("128 MILIARDI", "128 MILIARDI DI €"), "tag": True, "bg": "blue",
                                   "xy": [1480, 250], "size": 74})
                if sez["titolo"].startswith("E IN"):
                    if j == 0:
                        fills += [{"geom": "romania", "color": "red", "at": 1.0, "alpha": 0.6},
                                  {"geom": "malta", "color": "red", "at": 3.5, "alpha": 0.6}]
                        labels += [{"at": 1.2, "text": "ROMANIA 30%", "lonlat": [24.9, 45.9], "tag": True, "bg": "red", "size": 46},
                                   {"at": 3.7, "text": "MALTA 24,2%", "lonlat": [14.4, 35.9], "dy": 40, "tag": True, "bg": "red", "size": 46}]
                    elif j == 1:
                        for nome in P:
                            if nome != "Italia":
                                fills.append({"geom": nome.lower().replace(" ", "_"), "color": "red", "at": 0.2, "alpha": 0.5})
                        labels.append({"at": 1.0, "text": "88% DELL'IVA MANCANTE", "tag": True, "bg": "red", "xy": [1440, 250], "size": 64})
                    elif j == len(sez["scene"]) - 1:
                        labels.append({"at": 0.6, "text": "IL BEL PAESE", "xy": [960, 190], "size": 88})
            sc["fills"] = fills
            if labels:
                sc["labels"] = labels
            S.append(sc)
    # correzioni a mano delle etichette (numero scena -> testo), controllate sui dati del rapporto
    ep = os.path.join(QUI, "etichette.json")
    if os.path.exists(ep):
        nomi = {k.upper() for k in P} | {"IL BEL PAESE"}
        for k, testo in json.load(open(ep, encoding="utf-8")).items():
            labs = [l for l in S[int(k) - 1].get("labels", []) if l["text"] not in nomi]
            if labs:
                labs[0]["text"] = testo
    sb = {"format": "16:9", "crf": 21, "maxrate": "4500k", "gap": 0.05, "tail": 1.2, "crossfade": 0.4,
          "fonti": "Commissione europea, VAT gap in Europe - Report 2025 (dati 2019-2023, stima 2024)",
          "geoms": geoms, "scenes": S}
    json.dump(sb, open(os.path.join(QUI, "storyboard.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(S), "scene;", sum(1 for s in S if s["style"] == "photo"), "foto;", sum(len(s["text"].split()) for s in S), "parole")


if __name__ == "__main__":
    main()
