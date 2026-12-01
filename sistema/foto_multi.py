#!/usr/bin/env python3
"""Scarica le foto di più luoghi in parallelo con foto_commons.py (senza problemi di apostrofi come con xargs).
Uso: python3 foto_multi.py lista.txt cartella_foto [paralleli=4] [foto_per_luogo=6]
lista.txt: una riga per luogo, "cartella|query" (es. "arena|Arena di Verona"). Salta i luoghi che hanno già griglia.jpg."""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

QUI = os.path.dirname(os.path.abspath(__file__))


def main():
    lista, base = sys.argv[1], sys.argv[2]
    par = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    n = sys.argv[4] if len(sys.argv) > 4 else "6"
    os.makedirs(base, exist_ok=True)  # prima: FileNotFoundError se la cartella delle foto non esisteva
    jobs = [l.split("|", 1) for l in open(lista, encoding="utf-8").read().strip().split("\n") if "|" in l]

    def run(j):
        d, q = j[0].strip(), j[1].strip()
        out = os.path.join(base, d)
        if os.path.exists(os.path.join(out, "griglia.jpg")):
            return
        with open(out + ".log", "w") as log:
            subprocess.run(["timeout", "1500", sys.executable, os.path.join(QUI, "foto_commons.py"), q, out, n], stdout=log, stderr=subprocess.STDOUT)
        ok = os.path.exists(os.path.join(out, "crediti.json"))
        print(d, "ok" if ok else "NON COMPLETO (rilancia)", flush=True)

    with ThreadPoolExecutor(par) as ex:
        list(ex.map(run, jobs))


if __name__ == "__main__":
    main()
