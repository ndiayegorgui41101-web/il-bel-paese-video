#!/usr/bin/env python3
"""Cerca foto vere con licenza libera su Wikimedia Commons e le scarica con i crediti.
Uso: python3 foto_commons.py "query" cartella [max]
Scrive cartella/NN.jpg, cartella/crediti.json e cartella/griglia.jpg (anteprime numerate)."""
import json, os, re, sys, time, urllib.parse, urllib.request
from PIL import Image, ImageDraw, ImageFont

UA = "IlBelPaeseVideo/1.0 (https://www.youtube.com/@il-belpaese)"
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = next((f for f in ("/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf",
                         os.path.join(HERE, "..", ".cache", "fonts", "Poppins-Bold.ttf")) if os.path.exists(f)),
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
OK = ("CC BY", "CC0", "Public domain", "PD", "Attribution")


def get(url, raw=False):
    for k in range(4):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60).read()
            return r if raw else json.loads(r)
        except urllib.error.HTTPError as e:
            time.sleep((20 if e.code == 429 else 3) * (k + 1))  # 429 = troppe richieste: aspetta di più
        except Exception:
            time.sleep(3 * (k + 1))
    raise RuntimeError(url)


def clean(s):
    return re.sub("<[^>]+>", "", s or "").strip()


def main(q, out, mx=12):
    os.makedirs(out, exist_ok=True)
    api = ("https://commons.wikimedia.org/w/api.php?action=query&generator=search&gsrnamespace=6&gsrlimit=40"
           "&prop=imageinfo&iiprop=url|size|extmetadata|mime&iiurlwidth=1920&format=json&gsrsearch="
           + urllib.parse.quote(q + " filetype:bitmap"))
    pages = sorted(get(api).get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 0))
    cred = json.load(open(os.path.join(out, "crediti.json"))) if os.path.exists(os.path.join(out, "crediti.json")) else []
    n = len(cred)
    for p in pages:
        ii = p["imageinfo"][0]; m = ii.get("extmetadata", {})
        lic = clean(m.get("LicenseShortName", {}).get("value"))
        if ii.get("mime") != "image/jpeg" or ii["width"] < 1600 or ii["width"] < ii["height"] * 0.9:
            continue
        if not lic.startswith(OK) or "NC" in lic or "ND" in lic:
            continue
        if any(c["title"] == p["title"] for c in cred):
            continue
        autore = clean(m.get("Artist", {}).get("value"))
        # autori che aggiungono condizioni proprie oltre alla licenza (es. "niente social"): meglio un'altra foto
        if len(autore) > 120 or re.search(r"social media|not in the public domain|send me a|contact me|permission", autore, re.I):
            continue
        n += 1
        path = os.path.join(out, f"{n:02d}.jpg")
        # Wikimedia ora dà le miniature su thumb.wikimedia.org: stesso file su upload.wikimedia.org/.../thumb
        url = re.sub(r"^https://thumb\.wikimedia\.org/", "https://upload.wikimedia.org/", ii["thumburl"]).split("?")[0]
        try:
            open(path, "wb").write(get(url, raw=True))
        except RuntimeError:
            n -= 1
            continue
        cred.append({"file": path, "title": p["title"], "author": clean(m.get("Artist", {}).get("value")),
                     "license": lic, "url": ii["descriptionurl"]})
        time.sleep(1)
        if n >= mx:
            break
    json.dump(cred, open(os.path.join(out, "crediti.json"), "w"), ensure_ascii=False, indent=1)
    # griglia
    ims = [Image.open(c["file"]).convert("RGB") for c in cred]
    tw, th = 400, 250; cols = 4
    g = Image.new("RGB", (tw * cols, th * ((len(ims) + cols - 1) // cols)), "white")
    for i, im in enumerate(ims):
        im.thumbnail((tw, th)); x, y = (i % cols) * tw, (i // cols) * th; g.paste(im, (x, y))
        ImageDraw.Draw(g).text((x + 8, y + 6), str(i + 1), fill="yellow", stroke_width=3, stroke_fill="black",
                               font=ImageFont.truetype(FONT, 34))
    g.save(os.path.join(out, "griglia.jpg"))
    print(len(cred), "foto")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 12)
