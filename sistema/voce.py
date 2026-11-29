#!/usr/bin/env python3
"""Voce di Tiziana (Gen AI Pro / Lumenon) una scena per file: s001.mp3, s002.mp3...
Uso: python3 voce.py storyboard.json cartella_audio
La chiave sta SOLO nella variabile d'ambiente LUMENON_API_KEY (mai in file o commit).
Una scena = un file: così mappe e foto partono esattamente sulla frase giusta, senza trascrizione.
Usa il campo "tts" della scena se c'è (testo scritto per la pronuncia), altrimenti "text"."""
import json, os, sys, time, urllib.parse, urllib.request

KEY = os.environ.get("LUMENON_API_KEY")
if not KEY:
    sys.exit("Manca LUMENON_API_KEY")
BASE = "https://lumenon.ai/api"
H = {"Authorization": f"Bearer {KEY}", "User-Agent": "barbara/1.0", "Content-Type": "application/json"}
VOICE, MODEL, SPEED = "RXoaSpLaWTEckJgPUBG3", "v4", 0.95  # Tiziana, Il Bel Paese
GRUPPO = 15  # Lumenon rifiuta oltre 20 task non finiti


def call(method, path, body=None):
    for k in range(4):
        try:
            req = urllib.request.Request(BASE + path, method=method, headers=H,
                                         data=json.dumps(body).encode() if body else None)
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (401, 403):
                raise
            time.sleep(5 * (k + 1))
        except Exception:
            time.sleep(5 * (k + 1))
    raise RuntimeError(path)


def crediti():
    return call("GET", "/v1/labs/credits")


def main():
    sb = json.load(open(sys.argv[1], encoding="utf-8")); out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    print("crediti:", json.dumps(crediti())[:300])
    # tasks.json: le richieste già fatte (e pagate) si riusano se il download si era interrotto
    tp = os.path.join(out, "tasks.json")
    fatti = json.load(open(tp)) if os.path.exists(tp) else {}
    todo = [(i, sc.get("tts", sc["text"])) for i, sc in enumerate(sb["scenes"], 1)
            if not os.path.exists(os.path.join(out, f"s{i:03d}.mp3"))]
    for g in range(0, len(todo), GRUPPO):
        ids = []
        for i, testo in todo[g:g + GRUPPO]:
            k = str(i)
            if k in fatti and fatti[k]["tts"] == testo:
                ids.append((i, fatti[k]["task_id"])); continue
            r = call("POST", "/v1/labs/task", {"input": testo, "voice_id": VOICE, "model_id": MODEL, "speed": SPEED,
                                                "stability": 0.75, "similarity": 0.5, "style": 0, "use_speaker_boost": True})
            fatti[k] = {"task_id": r["task_id"], "tts": testo}
            json.dump(fatti, open(tp, "w"), ensure_ascii=False, indent=1)
            ids.append((i, r["task_id"]))
        for i, tid in ids:
            while (t := call("GET", f"/v1/labs/task/{tid}"))["status"] != "completed":
                if t["status"] in ("failed", "error"):
                    raise RuntimeError(f"scena {i}: {t}")
                time.sleep(4)
            req = urllib.request.Request(t["result"], headers={"User-Agent": "barbara/1.0"})
            try:
                dati = urllib.request.urlopen(req, timeout=120).read()
            except Exception as e:
                sys.exit(f"scena {i}: download dell'audio fallito da {urllib.parse.urlparse(t['result']).netloc}: {e}")
            f = os.path.join(out, f"s{i:03d}.mp3")
            open(f + ".tmp", "wb").write(dati); os.replace(f + ".tmp", f)  # mai un mp3 vuoto
            print(i, "ok", flush=True)

if __name__ == "__main__":
    main()
