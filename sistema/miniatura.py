#!/usr/bin/env python3
"""Miniature YouTube 1280x720 per i video lunghi: 3 varianti (A, B, C) da fotogrammi del video.
A = testo giallo grande su sfumatura scura; B = etichetta rossa con testo bianco; C = foto vera pulita (--foto) con cornice bianca + testo in alto.
Testo: massimo 2-3 parole, NON ripete il titolo. Niente testo in basso a destra (lì YouTube mette la durata).
Uso: python3 miniatura.py video.mp4 cartella_out --testo "PIÙ RICCHE" [--t 30 --t 95 --t 200] [--sopra "ITALIA"] [--foto foto_originale.jpg] [--fuoco 0.5,0.45 --zoom 1.6]
"""
import argparse, os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1280, 720
GF = "/usr/share/fonts/truetype/google-fonts"
FONT = next((p for p in (f"{GF}/Poppins-Bold.ttf", f"{GF}/ofl/poppins/Poppins-Bold.ttf",
                         os.path.join(HERE, "..", ".cache", "fonts", "Poppins-Bold.ttf")) if os.path.exists(p)), None)
if not FONT:
    raise SystemExit("Manca Poppins-Bold.ttf: lancia bash sistema/setup.sh")
GIALLO, ROSSO, BLU = (255, 214, 0), (214, 40, 40), (25, 70, 160)


def durata(video):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video],
                         capture_output=True, text=True).stdout.strip()
    return float(out or 0)


def fotogramma(src, t, fuoco=None, zoom=1.0):
    if src.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
        im = Image.open(src)
    else:
        f = tempfile.mktemp(suffix=".png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", src, "-frames:v", "1", f], check=True)
        im = Image.open(f)
    im = im.convert("RGB")
    r = max(W / im.width, H / im.height) * (zoom if fuoco else 1.0)
    im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2
    if fuoco:  # il punto fuoco (frazioni del fotogramma) va a destra, al 70% della larghezza: a sinistra c'è il testo
        x = min(max(0, int(fuoco[0] * im.width - 0.70 * W)), im.width - W)
        y = min(max(0, int(fuoco[1] * im.height - 0.5 * H)), im.height - H)
    im = im.crop((x, y, x + W, y + H))
    im = ImageEnhance.Color(im).enhance(1.25)
    return ImageEnhance.Contrast(im).enhance(1.12)


def adatta(dr, testo, larghezza, massimo):
    s = massimo
    while s > 40:
        f = ImageFont.truetype(FONT, s)
        if dr.textbbox((0, 0), testo, font=f)[2] <= larghezza:
            return f
        s -= 4
    return ImageFont.truetype(FONT, s)


def righe(testo):
    p = testo.split()
    if len(p) <= 2:
        return [testo]
    m = (len(p) + 1) // 2
    return [" ".join(p[:m]), " ".join(p[m:])]


def scrivi(dr, xy, testo, f, colore, bordo=8):
    dr.text(xy, testo, font=f, fill=colore, stroke_width=bordo, stroke_fill=(0, 0, 0))


def variante_a(im, testo, sopra):
    g = Image.new("L", (W, H))
    for x in range(W):
        g.paste(int(235 * max(0, 1 - x / (W * 0.8))), (x, 0, x + 1, H))
    im = Image.composite(Image.new("RGB", (W, H)), im, g)
    dr = ImageDraw.Draw(im)
    y = 120
    if sopra:
        fs = adatta(dr, sopra, 560, 70)
        dr.rectangle((60, y, 60 + dr.textbbox((0, 0), sopra, font=fs)[2] + 36, y + fs.size + 30), fill=BLU)
        dr.text((78, y + 8), sopra, font=fs, fill="white")
        y += fs.size + 60
    for r in righe(testo.upper()):
        f = adatta(dr, r, 680, 150)
        scrivi(dr, (60, y), r, f, GIALLO)
        y += f.size + 20
    return im


def variante_b(im, testo, sopra):
    dr = ImageDraw.Draw(im)
    rr = righe(testo.upper())
    f = min((adatta(dr, r, 760, 120) for r in rr), key=lambda x: x.size)
    y = 90
    for r in rr:
        w = dr.textbbox((0, 0), r, font=f)[2]
        dr.rectangle((50, y, 50 + w + 50, y + f.size + 36), fill=ROSSO)
        dr.text((75, y + 10), r, font=f, fill="white")
        y += f.size + 52
    if sopra:
        fs = adatta(dr, sopra, 500, 64)
        scrivi(dr, (55, y + 10), sopra.upper(), fs, "white", 6)
    return im


def variante_c(im, testo, sopra):
    im = im.filter(ImageFilter.UnsharpMask(2, 80, 2))
    dr = ImageDraw.Draw(im)
    dr.rectangle((0, 0, W - 1, H - 1), outline="white", width=18)
    rr = righe(testo.upper())
    f = min((adatta(dr, r, 700, 130) for r in rr), key=lambda x: x.size)
    y = 60  # in alto: in basso a sinistra i fotogrammi hanno il cartellino del luogo
    if sopra:
        fs = adatta(dr, sopra, 500, 60)
        scrivi(dr, (60, y), sopra.upper(), fs, GIALLO, 6)
        y += fs.size + 24
    for r in rr:
        scrivi(dr, (60, y), r, f, "white", 9)
        y += f.size + 18
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video", help="mp4 del video, oppure un'immagine")
    ap.add_argument("out")
    ap.add_argument("--testo", required=True, help="2-3 parole, diverse dal titolo")
    ap.add_argument("--sopra", default="", help="parola piccola sopra/sotto (es. ITALIA)")
    ap.add_argument("--foto", help="foto originale (senza cartellino) per la variante C")
    ap.add_argument("--fuoco", help="x,y (0-1) del soggetto nei fotogrammi di A e B, es. 0.5,0.45 per l'Italia al centro")
    ap.add_argument("--zoom", type=float, default=1.6, help="ingrandimento quando si usa --fuoco")
    ap.add_argument("--t", type=float, action="append", help="secondi dei 3 fotogrammi (A, B, C)")
    a = ap.parse_args()
    if len(a.testo.split()) > 3:
        raise SystemExit("Testo troppo lungo: massimo 3 parole")
    os.makedirs(a.out, exist_ok=True)
    d = 0 if a.video.lower().endswith((".png", ".jpg", ".jpeg", ".webp")) else durata(a.video)
    ts = (a.t or []) + [d * x for x in (0.12, 0.45, 0.7)]
    for i, (k, fn) in enumerate((("A", variante_a), ("B", variante_b), ("C", variante_c))):
        p = os.path.join(a.out, f"miniatura_{k}.jpg")
        src = a.foto if (k == "C" and a.foto) else a.video
        fz = [float(v) for v in a.fuoco.split(",")] if (a.fuoco and k != "C") else None
        fn(fotogramma(src, ts[i], fz, a.zoom), a.testo, a.sopra).save(p, quality=90)
        print(p, f"({os.path.getsize(p) // 1024} KB)")


if __name__ == "__main__":
    main()
