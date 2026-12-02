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
            if e.code == 429 and "api.php" in url:
                raise RuntimeError(url)  # API limitata: si passa subito alla ricerca HTML
            time.sleep((20 if e.code == 429 else 3) * (k + 1))  # 429 = troppe richieste: aspetta di più
        except Exception:
            time.sleep(3 * (k + 1))
    raise RuntimeError(url)


def pagine_html(q, n=12):
    """Riserva quando l'API di Commons risponde 429 (indirizzi cloud condivisi): cerca dalla pagina HTML
    e legge licenza, autore e dimensioni dalla scheda di ogni file. Restituisce pagine nel formato dell'API."""
    s = get("https://commons.wikimedia.org/w/index.php?title=Special:MediaSearch&type=image&search="
            + urllib.parse.quote(q + " filetype:bitmap"), raw=True).decode("utf-8", "replace")
    nomi = []
    for f in re.findall(r'File:([^"<>?#]+\.(?:jpg|jpeg|JPG|JPEG))', s):
        f = urllib.parse.unquote(f).replace(" ", "_")
        if f not in nomi:
            nomi.append(f)
    pagine = []
    for i, f in enumerate(nomi[:n]):
        url = "https://commons.wikimedia.org/wiki/File:" + urllib.parse.quote(f)
        try:
            h = get(url, raw=True).decode("utf-8", "replace")
        except RuntimeError:
            continue
        time.sleep(1)
        orig = re.search(r'class="fullImageLink"[^>]*><a href="([^"?]+)', h)
        dim = re.search(r"\((\d[\d,]*) × (\d[\d,]*) pixels, file size", h)
        lic = re.search(r'class="licensetpl(?:&#95;|_)short"[^>]*>([^<]+)<', h)
        aut = re.search(r'id="fileinfotpl(?:&#95;|_)aut"[^>]*>.*?</td>\s*<td[^>]*>(.*?)</td>', h, re.S)
        perm = re.search(r'id="fileinfotpl(?:&#95;|_)perm"[^>]*>.*?</td>\s*<td[^>]*>(.*?)</td>', h, re.S)
        if not (orig and dim and lic and aut):
            continue  # senza autore non possiamo dare i crediti
        if perm and re.search(r"social media|not in the public domain|send me a|contact me", clean(perm.group(1)), re.I):
            continue  # condizioni extra dell'autore
        w, hh = int(dim.group(1).replace(",", "")), int(dim.group(2).replace(",", ""))
        o = orig.group(1)
        thumb = o if w <= 1920 else o.replace("/wikipedia/commons/", "/wikipedia/commons/thumb/") + "/1920px-" + o.rsplit("/", 1)[1]
        pagine.append({"title": "File:" + f, "index": i, "imageinfo": [{
            "mime": "image/jpeg", "width": w, "height": hh, "thumburl": thumb, "descriptionurl": url,
            "extmetadata": {"LicenseShortName": {"value": lic.group(1)}, "Artist": {"value": aut.group(1) if aut else ""}}}]})
    return pagine


def clean(s):
    return re.sub("<[^>]+>", "", s or "").strip()


def main(q, out, mx=12):
    os.makedirs(out, exist_ok=True)
    api = ("https://commons.wikimedia.org/w/api.php?action=query&generator=search&gsrnamespace=6&gsrlimit=40"
           "&prop=imageinfo&iiprop=url|size|extmetadata|mime&iiurlwidth=1920&format=json&gsrsearch="
           + urllib.parse.quote(q + " filetype:bitmap"))
    try:
        pages = sorted(get(api).get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 0))
    except RuntimeError:
        print("API di Commons non disponibile (429): uso la ricerca dalla pagina HTML", flush=True)
        pages = pagine_html(q)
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
        # crediti salvati dopo ogni foto: se un download si blocca o il processo viene fermato, le foto già scaricate restano usabili
        json.dump(cred, open(os.path.join(out, "crediti.json"), "w"), ensure_ascii=False, indent=1)
        time.sleep(1)
        if n >= mx:
            break
    json.dump(cred, open(os.path.join(out, "crediti.json"), "w"), ensure_ascii=False, indent=1)
    # griglia (nessuna foto valida: niente griglia, prima si fermava con "cannot write empty image")
    if not cred:
        print("0 foto: prova una query diversa"); return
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
