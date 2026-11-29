#!/usr/bin/env python3
"""Numeri in lettere per la voce (campo "tts" dello storyboard), in italiano.
  tts("Nel 2023 mancava il 15,3% dell'IVA: 2,7 miliardi")
  -> "Nel duemilaventitré mancava il quindici virgola tre per cento dell'Iva: due virgola sette miliardi"
Uso da riga di comando: python3 numeri_it.py "testo"
"""
import re
import sys

UNITA = ["zero", "uno", "due", "tre", "quattro", "cinque", "sei", "sette", "otto", "nove", "dieci", "undici",
         "dodici", "tredici", "quattordici", "quindici", "sedici", "diciassette", "diciotto", "diciannove"]
DECINE = ["", "", "venti", "trenta", "quaranta", "cinquanta", "sessanta", "settanta", "ottanta", "novanta"]


def _sotto_mille(n):
    if n < 20:
        return UNITA[n]
    if n < 100:
        d, u = divmod(n, 10)
        t = DECINE[d]
        if u in (1, 8):
            t = t[:-1]  # ventuno, ventotto
        return t + ("" if u == 0 else ("tré" if u == 3 else UNITA[u]))
    c, r = divmod(n, 100)
    testa = "cento" if c == 1 else UNITA[c] + "cento"
    if r == 0:
        return testa
    coda = _sotto_mille(r)
    if coda.startswith("ott"):  # centotto, centottanta
        testa = testa[:-1]
    return testa + coda


def intero(n):
    n = int(n)
    if n < 0:
        return "meno " + intero(-n)
    if n < 1000:
        return _sotto_mille(n)
    if n < 1_000_000:
        m, r = divmod(n, 1000)
        testa = "mille" if m == 1 else _sotto_mille(m).replace("tré", "tre") + "mila"
        return testa + ("" if r == 0 else intero(r))
    if n < 1_000_000_000:
        m, r = divmod(n, 1_000_000)
        testa = "un milione" if m == 1 else intero(m) + " milioni"
        return testa + ("" if r == 0 else " " + intero(r))
    m, r = divmod(n, 1_000_000_000)
    testa = "un miliardo" if m == 1 else intero(m) + " miliardi"
    return testa + ("" if r == 0 else " " + intero(r))


def numero(s):
    """'2,7' -> 'due virgola sette'; '12.345' (migliaia col punto) -> 'dodicimilatrecentoquarantacinque'."""
    s = s.strip()
    if re.fullmatch(r"\d{1,3}(\.\d{3})+", s):
        return intero(s.replace(".", ""))
    if "," in s:
        a, b = s.split(",", 1)
        dec = intero(b) if not b.startswith("0") else " ".join(UNITA[int(c)] for c in b)
        return f"{intero(a)} virgola {dec}"
    return intero(s)


def tts(testo):
    t = testo
    t = re.sub(r"\bIVA\b", "Iva", t)
    t = re.sub(r"(\d+(?:,\d+)?)\s*%", lambda m: numero(m.group(1)) + " per cento", t)
    t = re.sub(r"(\d{1,3}(?:\.\d{3})+|\d+(?:,\d+)?)", lambda m: numero(m.group(1)), t)
    return t


if __name__ == "__main__":
    print(tts(" ".join(sys.argv[1:]) or "Nel 2023 mancava il 15,3% dell'IVA: 2,7 miliardi, 128 miliardi, l'1%, 2019, 1.351.160"))
