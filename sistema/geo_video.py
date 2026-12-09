#!/usr/bin/env python3
"""Il Bel Paese - motore video di mappe nello stile Vsub/GeoGlobeTales (16:9 o 9:16), senza Vsub.
Mappe: satellite Sentinel-2 cloudless (EOX, CC BY 4.0), stradale OpenStreetMap (ODbL), antica disegnata in codice;
foto vere (Wikimedia Commons) con zoom lento e cartellino.
Uso: python3 geo_video.py storyboard.json out.mp4 [--audio cartella_con_s001.mp3...] [--preview]
Formato dello storyboard: vedi CLAUDE.md e esempi/.
"""
import json, math, os, subprocess, sys, argparse, io, time, urllib.request, hashlib
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import Pool
import numpy as np
import shapely
import cairo
import geopandas as gpd
from shapely.geometry import shape, mapping
from shapely.ops import unary_union, transform as shp_transform
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

W, H, FPS, SR = 1080, 1920, 30, 44100
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
TILES = os.path.join(HERE, "..", ".cache", "tiles")
GF = "/usr/share/fonts/truetype/google-fonts"
FONTS_LOCAL = os.path.join(HERE, "..", ".cache", "fonts")  # scaricati da setup.sh


def _font_path(*cands):
    for c in cands:
        if os.path.exists(c):
            return c
    raise SystemExit(f"Manca il font {os.path.basename(cands[0])}: lancia bash sistema/setup.sh")


F_LABEL = _font_path(f"{GF}/Poppins-Bold.ttf", f"{GF}/ofl/poppins/Poppins-Bold.ttf", f"{FONTS_LOCAL}/Poppins-Bold.ttf")
F_YEAR = _font_path(f"{GF}/ofl/crimsontext/CrimsonText-Bold.ttf", f"{FONTS_LOCAL}/CrimsonText-Bold.ttf")
F_EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
UA = "IlBelPaeseShorts/1.0 (map shorts renderer)"

SOURCES = {
    "satellite": ("https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/{z}/{y}/{x}.jpg", 14),
    "street": ("https://tile.openstreetmap.org/{z}/{x}/{y}.png", 15),
}
COL = {"blue": (47, 104, 214), "red": (214, 52, 52), "terra": (201, 113, 90), "orange": (222, 150, 60),
       "tan": (176, 150, 112), "yellow": (250, 204, 40), "green": (90, 150, 70)}
V_SEA, V_LAND, V_LINE = (226, 212, 182), (240, 228, 204), (165, 140, 105)


# ------------------------------------------------------------ proiezione
def merc(lon, lat):
    s = math.sin(math.radians(max(min(lat, 85), -85)))
    return (lon + 180) / 360, 0.5 - math.log((1 + s) / (1 - s)) / (4 * math.pi)


def merc_np(x, y):
    x = np.asarray(x); y = np.clip(np.asarray(y), -85, 85)
    s = np.sin(np.radians(y))
    return (x + 180) / 360, 0.5 - np.log((1 + s) / (1 - s)) / (4 * np.pi)


def to_screen(cam, lon, lat):
    cx, cy, z = cam; mx, my = merc(lon, lat); mcx, mcy = merc(cx, cy); s = 256 * 2 ** z
    return (mx - mcx) * s + W / 2, (my - mcy) * s + H / 2


# ------------------------------------------------------------ tasselli
_tile_mem = {}


def tile_path(src, z, x, y):
    return os.path.join(TILES, src, str(z), str(x), f"{y}.img")


def fetch_tile(args):
    src, z, x, y = args
    p = tile_path(src, z, x, y)
    if os.path.exists(p):
        return
    os.makedirs(os.path.dirname(p), exist_ok=True)
    url = SOURCES[src][0].format(z=z, x=x, y=y)
    for k in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            data = urllib.request.urlopen(req, timeout=30).read()
            open(p, "wb").write(data); return
        except Exception as e:
            time.sleep(1 + k)
    print("tassello mancante", url)


def tile_zoom(src, z):
    return max(0, min(SOURCES[src][1], math.ceil(z - 0.15)))


def tiles_for(src, cam):
    cx, cy, z = cam; zt = tile_zoom(src, z); n = 2 ** zt
    mcx, mcy = merc(cx, cy); s = 256 * 2 ** z
    x0 = (mcx - W / 2 / s) * n; x1 = (mcx + W / 2 / s) * n
    y0 = (mcy - H / 2 / s) * n; y1 = (mcy + H / 2 / s) * n
    out = []
    for tx in range(int(math.floor(x0)), int(math.floor(x1)) + 1):
        for ty in range(max(0, int(math.floor(y0))), min(n - 1, int(math.floor(y1))) + 1):
            out.append((src, zt, tx % n, ty))
    return zt, (x0, y0, x1, y1), out


def get_tile(src, z, x, y):
    k = (src, z, x, y)
    if k not in _tile_mem:
        p = tile_path(*k)
        try:
            im = Image.open(p).convert("RGB")
        except Exception:
            im = Image.new("RGB", (256, 256), (60, 80, 100))
        if src == "street":  # tono più chiaro e morbido, come nel video Vsub
            im = ImageEnhance.Color(im).enhance(0.85)
        if len(_tile_mem) > 2500:
            _tile_mem.clear()
        _tile_mem[k] = im
    return _tile_mem[k]


def raster_view(src, cam):
    zt, (x0, y0, x1, y1), tl = tiles_for(src, cam)
    ix0, iy0 = int(math.floor(x0)), int(math.floor(y0))
    ix1, iy1 = int(math.floor(x1)), int(math.floor(y1))
    canvas = Image.new("RGB", ((ix1 - ix0 + 1) * 256, (iy1 - iy0 + 1) * 256), (30, 50, 70))
    n = 2 ** zt
    for tx in range(ix0, ix1 + 1):
        for ty in range(iy0, iy1 + 1):
            if 0 <= ty < n:
                canvas.paste(get_tile(src, zt, tx % n, ty), ((tx - ix0) * 256, (ty - iy0) * 256))
    box = ((x0 - ix0) * 256, (y0 - iy0) * 256, (x1 - ix0) * 256, (y1 - iy0) * 256)
    return canvas.resize((W, H), Image.BILINEAR if (box[2] - box[0]) < W * 1.3 else Image.LANCZOS, box=box)


# ------------------------------------------------------------ geometrie
GEOMS = {}


def load_geoms(names):
    w = None
    for nm, spec in names.items():
        if spec.get("country"):
            if w is None:
                w = gpd.read_file(os.path.join(DATA, "countries.geojson"))
            if spec["country"] == "Switzerland":
                g = unary_union(list(gpd.read_file(os.path.join(DATA, "ch_precise.geojson")).geometry))
            else:
                g = unary_union(list(w[w.ADMIN == spec["country"]].geometry))
                if spec["country"] == "Italy":  # confine preciso con la Svizzera
                    ch = unary_union(list(gpd.read_file(os.path.join(DATA, "ch_precise.geojson")).geometry))
                    g = g.difference(ch)
        elif spec.get("region"):
            r = gpd.read_file(os.path.join(DATA, "regioni.geojson"))
            g = unary_union(list(r[r.reg_name.isin(spec["region"])].geometry))
        elif spec.get("province"):
            r = gpd.read_file(os.path.join(DATA, "province.geojson"))
            g = unary_union(list(r[r.prov_name.isin(spec["province"])].geometry))
        elif spec.get("comune"):
            r = gpd.read_file(os.path.join(DATA, "comuni.geojson"))
            g = unary_union(list(r[r.name.isin(spec["comune"])].geometry))
        elif spec.get("nuts"):  # regioni europee NUTS 2 (codici Eurostat, es. ["ES30", "ITH1"])
            r = gpd.read_file(os.path.join(DATA, "nuts2.geojson"))
            g = unary_union(list(r[r.NUTS_ID.isin(spec["nuts"])].geometry))
        elif spec.get("admin1"):  # {"admin": "France", "name": ["Corse"]}
            r = gpd.read_file(os.path.join(DATA, "admin1.geojson"))
            g = unary_union(list(r[(r.admin == spec["admin1"]["admin"]) & r.name.isin(spec["admin1"]["name"])].geometry))
        elif spec.get("parts"):
            from shapely.geometry import MultiPolygon
            ps = []
            for gg in gpd.read_file(os.path.join(DATA, spec["file"])).geometry:
                ps += list(getattr(gg, "geoms", [gg]))
            g = MultiPolygon([p for p in ps if p.geom_type == "Polygon"])
        else:
            g = unary_union(list(gpd.read_file(os.path.join(DATA, spec["file"])).geometry))
        if spec.get("bbox"):  # [lon_min, lat_min, lon_max, lat_max]: taglia i territori lontani (es. Guyana francese)
            from shapely.geometry import box
            g = g.intersection(box(*spec["bbox"]))
        if g.is_empty:
            raise SystemExit(f"geometria vuota: {nm} {spec}")
        # shapely 2: trasformazione vettoriale (prima shapely.ops.transform: deprecata, centinaia di avvisi nel log)
        g = shapely.transform(g, lambda c: np.column_stack(merc_np(c[:, 0], c[:, 1])))
        GEOMS[nm] = {"g": g, "lv": {}}


def geom_at(nm, z):
    zi = int(z)
    d = GEOMS[nm]["lv"]
    if zi not in d:
        d[zi] = GEOMS[nm]["g"].simplify(0.6 / (256 * 2 ** zi), preserve_topology=True)
    return d[zi]


def cairo_path(ctx, g, cam):
    cx, cy, z = cam; mcx, mcy = merc(cx, cy); s = 256 * 2 ** z
    polys = getattr(g, "geoms", [g])
    for p in polys:
        if p.geom_type != "Polygon":
            continue
        for ring in [p.exterior] + list(p.interiors):
            c = np.asarray(ring.coords)
            xs = (c[:, 0] - mcx) * s + W / 2; ys = (c[:, 1] - mcy) * s + H / 2
            if xs.max() < -2000 or xs.min() > W + 2000 or ys.max() < -2000 or ys.min() > H + 2000:
                continue
            if np.ptp(xs) < 2.5 and np.ptp(ys) < 2.5:  # isolette più piccole di un pixel: solo rumore
                continue
            ctx.move_to(xs[0], ys[0])
            for X, Y in zip(xs[1:], ys[1:]):
                ctx.line_to(X, Y)
            ctx.close_path()


# ------------------------------------------------------------ tempi
def audio_dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout.strip())


def timeline(sb, adir):
    if sb.get("audio_file"):
        sc_ = sb["scenes"]; tot = audio_dur(sb["audio_file"])
        for i, sc in enumerate(sc_):
            sc["audio"] = None
            sc["dur"] = (sc_[i + 1]["start"] if i + 1 < len(sc_) else tot) - sc["start"]
        sc_[0]["audio"] = sb["audio_file"]
        fine_percorsi(sb)
        return tot + sb.get("tail", 0.6)
    t = 0.0
    for i, sc in enumerate(sb["scenes"], 1):
        p = os.path.join(adir, f"s{i:03d}.mp3") if adir else None
        if p and os.path.exists(p):
            sc["audio"] = p; sc["dur"] = audio_dur(p) + sb.get("gap", 0.05)
        else:
            # senza voce: stima con la velocità di Tiziana (circa 143 parole al minuto, misurata il 29/11)
            sc["audio"] = None; sc["dur"] = len(sc.get("tts", sc["text"]).split()) / (143 / 60) + sb.get("gap", 0.05)
        sc["start"] = t; t += sc["dur"]
    fine_percorsi(sb)
    return t + sb.get("tail", 0.6)


def fine_percorsi(sb):
    """Un percorso deve finire dentro la sua scena: se parte troppo tardi lo si anticipa (9/12: le linee
    Trieste-Zagabria e Vienna-Bratislava si fermavano a metà perché partivano sull'ultima parola della frase)."""
    for sc in sb["scenes"]:
        for r in sc.get("routes", []):
            r["dur"] = min(r["dur"], max(0.8, sc["dur"] - 0.6))
            r["at"] = round(max(0.0, min(r["at"], sc["dur"] - r["dur"] - 0.4)), 2)


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def cam_keys(sb):
    keys = []
    for sc in sb["scenes"]:
        for k in sc.get("camera", []):
            keys.append((sc["start"] + k[0], k[1], k[2], k[3], k[4] if len(k) > 4 else 0.9))
    return keys


def cam_at(keys, t):
    _, lon, lat, z, _ = keys[0]; mx, my = merc(lon, lat); hold = 0
    for k in keys[1:]:
        if t < k[0]:
            break
        a = ease((t - k[0]) / k[4])
        tx, ty = merc(k[1], k[2])
        # zoom-out/zoom-in morbido sui grandi spostamenti
        mx += (tx - mx) * a; my += (ty - my) * a; z += (k[3] - z) * a
        hold = k[0] + k[4]
    z += 0.025 * max(0, t - hold)  # camera sempre in movimento
    lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * my))))
    return (mx * 360 - 180, lat, z)


# ------------------------------------------------------------ disegno
_fonts = {}


def font(path, size):
    k = (path, int(size))
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(path, int(size))
    return _fonts[k]


_emoji = {}


def emoji_img(ch, size):
    if ch not in _emoji:
        f = ImageFont.truetype(F_EMOJI, 109)
        im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((80, 80), ch, font=f, embedded_color=True, anchor="mm")
        _emoji[ch] = im.crop(im.getbbox())
    e = _emoji[ch]; sc = size / max(e.size)
    return e.resize((max(1, int(e.width * sc)), max(1, int(e.height * sc))), Image.LANCZOS)


def pop_scale(age, d=0.28):
    if age < 0:
        return 0.0
    if age >= d:
        return 1.0
    x = age / d
    return 1 + 0.18 * math.sin(x * math.pi) * (1 - x) * 2 if x > 0.35 else ease(x / 0.35) * 1.1


def fade(t, t0, t1=None, d=0.3):
    if t < t0:
        return 0.0
    a = min(1.0, (t - t0) / d)
    if t1 is not None and t > t1:
        a = max(0.0, 1 - (t - t1) / d)
    return a


def label(img, xy, text, size, color=(255, 255, 255), a=1.0, scale=1.0, f=F_LABEL, shadow=True, anchor="mm",
          outline=None):
    if a <= 0 or scale <= 0:
        return
    fs = max(4, size * scale)
    ft = font(f, fs)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if shadow:
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((xy[0] + 3, xy[1] + 4), text, font=ft, fill=(0, 0, 0, 170), anchor=anchor)
        lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
    if outline:
        d.text(xy, text, font=ft, fill=color, anchor=anchor, stroke_width=outline[0], stroke_fill=outline[1])
    else:
        d.text(xy, text, font=ft, fill=color, anchor=anchor)
    if a < 1:
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(lay)


def paste_center(img, sprite, xy, a=1.0):
    if a < 1:
        sprite = sprite.copy(); sprite.putalpha(sprite.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(sprite, (int(xy[0] - sprite.width / 2), int(xy[1] - sprite.height / 2)))


def vintage_base(cam, sc):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    ctx.set_source_rgb(*[c / 255 for c in V_SEA]); ctx.paint()
    z = cam[2]
    for nm in sc.get("vintage_land", ["europe"]):
        g = geom_at(nm, z)
        cairo_path(ctx, g, cam)
        ctx.set_source_rgb(*[c / 255 for c in V_LAND]); ctx.fill_preserve()
        ctx.set_source_rgba(*[c / 255 for c in V_LINE], 0.9); ctx.set_line_width(2.2); ctx.stroke()
    return surf


def surface_to_pil(surf):
    buf = np.ndarray((H, W, 4), np.uint8, surf.get_data())
    arr = buf[..., [2, 1, 0, 3]].copy()  # BGRA premoltiplicato -> RGBA
    a = arr[..., 3:4].astype(np.float32)
    arr[..., :3] = np.where(a > 0, np.clip(arr[..., :3] * 255.0 / np.maximum(a, 1), 0, 255), 0).astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


_photos = {}


def photo_frame(sc, lt):
    p = sc["photo"]
    if p not in _photos:
        _photos[p] = Image.open(p).convert("RGB")
    im = _photos[p]; iw, ih = im.size
    # rettangolo che copre il formato
    if iw / ih > W / H:
        bh = ih; bw = ih * W / H
    else:
        bw = iw; bh = iw * H / W
    x = min(1.0, max(0.0, lt / max(sc["dur"], 0.1)))
    mv = sc.get("motion", "in")
    z0, z1 = {"in": (1.0, 1.14), "out": (1.14, 1.0)}.get(mv, (1.1, 1.1))
    z = z0 + (z1 - z0) * x
    cw, ch = bw / z, bh / z
    fx, fy = sc.get("focus", [0.5, 0.5])
    if mv == "left":
        fx = 0.5 + 0.35 * (0.5 - x)
    elif mv == "right":
        fx = 0.5 + 0.35 * (x - 0.5)
    cx = min(max(fx * iw, cw / 2), iw - cw / 2); cy = min(max(fy * ih, ch / 2), ih - ch / 2)
    return im.resize((W, H), Image.BICUBIC, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)).convert("RGBA")


def name_tag(img, text, age):
    k = ease(age / 0.35)
    if k <= 0:
        return
    ft = font(F_LABEL, 46 if W > H else 50); dr = ImageDraw.Draw(img)
    x0 = 80 if W > H else 70; y0 = H - (170 if W > H else 760)
    tw = dr.textlength(text, font=ft)
    x0 += int((1 - k) * -40)
    dr.rounded_rectangle([x0, y0, x0 + tw + 56, y0 + 84], radius=16, fill=(255, 255, 255, int(235 * k)))
    dr.rectangle([x0, y0, x0 + 10, y0 + 84], fill=COL["yellow"])
    dr.text((x0 + 32, y0 + 42), text, font=ft, fill=(25, 25, 30, int(255 * k)), anchor="lm")


def montage_cuts(sc):
    """Istanti (assoluti) dei tagli di una scena foto: uno all'inizio, più uno per ogni foto di "photos"."""
    if not sc.get("photos"):
        return [sc["start"]]
    n = len(sc["photos"]); seg = sc["dur"] / n
    return [sc["start"] + k * seg for k in range(n)]


def draw_scene(sb, sc, t, cam):
    st = sc["style"]; lt = t - sc["start"]
    if st == "photo" and sc.get("photos"):
        # montaggio veloce (intro "fast pace"): le foto si alternano a intervalli uguali, ognuna col suo flash
        n = len(sc["photos"]); seg = sc["dur"] / n; k = min(n - 1, max(0, int(lt // seg)))
        sub = {kk: vv for kk, vv in sc.items() if kk not in ("photos", "tag", "credit")}
        sub.update(sc["photos"][k]); sub["start"] = sc["start"] + k * seg; sub["dur"] = seg
        sub["labels"] = sc.get("labels", []); sub["icons"] = sc.get("icons", [])
        sub["_t0"] = sc["start"]
        return draw_scene(sb, sub, t, cam)
    if st == "photo":
        img = photo_frame(sc, lt)
        if sc.get("tag"):
            name_tag(img, sc["tag"], lt - sc.get("tag_at", 0.4 if not sc.get("_t0") else 0.1))
        draw_marks(img, sc, t - sc.get("_t0", sc["start"]), cam)
        return img
    if st == "vintage":
        surf = vintage_base(cam, sc)
    else:
        base = raster_view(st, cam).convert("RGBA")
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    # aree colorate
    for ov in sc.get("fills", []):
        a = fade(lt, ov["at"], ov.get("until"), 0.4) * ov.get("alpha", 0.55)
        if a <= 0:
            continue
        g = geom_at(ov["geom"], cam[2]); c = COL[ov["color"]]
        cairo_path(ctx, g, cam)
        ctx.set_source_rgba(c[0] / 255, c[1] / 255, c[2] / 255, a); ctx.fill_preserve()
        ctx.set_source_rgba(1, 1, 1, min(1, a * 1.6) if st != "vintage" else 0)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)  # niente punte bianche sulle isolette (giunzioni a spigolo)
        ctx.set_line_width(ov.get("lw", 3)); ctx.stroke()
    # percorso
    for r in sc.get("routes", []):
        p = ease((lt - r["at"]) / r["dur"])
        if p <= 0:
            continue
        pts = [to_screen(cam, lo, la) for lo, la in r["pts"]]
        seg = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]; L = sum(seg) * p
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        acc = 0; path = [pts[0]]; head = pts[0]
        for i, sl in enumerate(seg):
            if acc + sl >= L:
                f = (L - acc) / sl if sl else 0
                head = (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f)
                path.append(head); break
            path.append(pts[i + 1]); acc += sl; head = pts[i + 1]
        for w_, col in ((14, (0.55, 0.42, 0.0)), (9, (0.98, 0.80, 0.16))):
            ctx.move_to(*path[0])
            for q in path[1:]:
                ctx.line_to(*q)
            ctx.set_source_rgb(*col); ctx.set_line_width(w_); ctx.stroke()
        r["_head"] = head
    # cerchi / pulsazioni
    for c in sc.get("rings", []):
        age = lt - c["at"]
        if age < 0 or (c.get("until") is not None and lt > c["until"]):
            continue
        x, y = to_screen(cam, *c["lonlat"]); rad = c.get("r", 70)
        k = pop_scale(age)
        ctx.arc(x, y, rad * k, 0, 2 * math.pi)
        col = COL[c.get("color", "yellow")]
        ctx.set_source_rgba(col[0] / 255, col[1] / 255, col[2] / 255, 1); ctx.set_line_width(c.get("lw", 6)); ctx.stroke()
        if c.get("pulse") and age < 1.4:
            for j in range(2):
                aa = age - j * 0.35
                if 0 <= aa < 1:
                    ctx.arc(x, y, rad * (1 + 2.2 * ease(aa)), 0, 2 * math.pi)
                    ctx.set_source_rgba(col[0] / 255, col[1] / 255, col[2] / 255, 1 - aa); ctx.set_line_width(5); ctx.stroke()
    over = surface_to_pil(surf)
    if st == "vintage":
        img = over
    else:
        img = base; img.alpha_composite(over)
    # puntini / pin
    for d in sc.get("dots", []):
        age = lt - d["at"]
        if age < 0 or (d.get("until") is not None and lt > d["until"]):
            continue
        x, y = to_screen(cam, *d["lonlat"]); k = pop_scale(age); r = 13 * k
        dr = ImageDraw.Draw(img)
        dr.ellipse([x - r - 5, y - r - 5, x + r + 5, y + r + 5], fill=(255, 255, 255))
        dr.ellipse([x - r, y - r, x + r, y + r], fill=COL[d.get("color", "yellow")])
    draw_marks(img, sc, lt, cam)
    return img


def draw_marks(img, sc, lt, cam):
    # icone (emoji) su mappa o su schermo
    for e in sc.get("icons", []):
        age = lt - e["at"]
        if age < 0 or (e.get("until") is not None and lt > e["until"] + 0.25):
            continue
        k = pop_scale(age); a = fade(lt, e["at"], e.get("until"), 0.25)
        if e.get("follow"):
            r = next(r for r in sc["routes"] if r["id"] == e["follow"]); xy = r.get("_head")
            if xy is None:
                continue
        elif "lonlat" in e:
            xy = to_screen(cam, *e["lonlat"])
        else:
            xy = e["xy"]
        bob = math.sin(lt * 5) * 6 if e.get("bob") else 0
        if e.get("bubble"):
            s = e["size"] * k
            ImageDraw.Draw(img).ellipse([xy[0] - s * 0.62, xy[1] - s * 0.62 + bob, xy[0] + s * 0.62, xy[1] + s * 0.62 + bob],
                                        fill=(255, 255, 255), outline=(40, 40, 40), width=4)
        if k > 0.05:
            paste_center(img, emoji_img(e["emoji"], e["size"] * k), (xy[0], xy[1] + bob), a)
    # etichette
    for l in sc.get("labels", []):
        a = fade(lt, l["at"], l.get("until"), 0.2)
        if a <= 0:
            continue
        xy = to_screen(cam, *l["lonlat"]) if "lonlat" in l else l["xy"]
        xy = (xy[0] + l.get("dx", 0), xy[1] + l.get("dy", 0))
        k = pop_scale(lt - l["at"])
        if k < 0.08:
            continue
        if l.get("tag"):  # etichetta con riquadro (es. OGGI, CHF)
            ft = font(F_LABEL, l["size"] * k); dr = ImageDraw.Draw(img)
            bb = dr.textbbox(xy, l["text"], font=ft, anchor="mm")
            dr.rounded_rectangle([bb[0] - 14, bb[1] - 8, bb[2] + 14, bb[3] + 8], radius=10,
                                 fill=COL.get(l.get("bg", "red")), outline=(255, 255, 255), width=3)
            dr.text(xy, l["text"], font=ft, fill=tuple(l.get("color", (255, 255, 255))), anchor="mm")
        else:
            label(img, xy, l["text"], l["size"], tuple(l.get("color", (255, 255, 255))), a, k,
                  F_YEAR if l.get("serif") else F_LABEL, shadow=l.get("shadow", True),
                  outline=l.get("outline"))
    # anno grande (mappa antica)
    if "year" in sc:
        y = sc["year"]; a = fade(lt, y["at"], None, 0.15); k = max(0.08, pop_scale(lt - y["at"], 0.35))
        label(img, (W / 2, y.get("y", 330)), y["text"], y.get("size", 150), (25, 20, 15), a, k, F_YEAR, shadow=False)


def chapter_card(img, text, age, sub=None):
    if age < 0 or age > 3.0:
        return
    a = min(ease(age / 0.4), ease((3.0 - age) / 0.5))
    dim = Image.new("RGBA", (W, H), (0, 0, 0, int(110 * a))); img.alpha_composite(dim)
    k = 0.92 + 0.08 * ease(age / 0.5)
    label(img, (W / 2, H / 2 - (30 if sub else 0)), text, 96 if W > H else 84, (255, 255, 255), a, k, F_YEAR)
    if sub:
        label(img, (W / 2, H / 2 + 60), sub, 40, (250, 204, 40), a, 1.0, F_LABEL)


def render_frame(args):
    fi, sb, keys = args
    t = fi / FPS
    cam = cam_at(keys, t)
    scenes = sb["scenes"]
    cur = max([s for s in scenes if s["start"] <= t] or [scenes[0]], key=lambda s: s["start"])
    img = draw_scene(sb, cur, t, cam)
    i = scenes.index(cur)
    xf = sb.get("crossfade", 0.35)
    if i > 0 and t - cur["start"] < xf and scenes[i - 1]["style"] != cur["style"]:
        prev = draw_scene(sb, scenes[i - 1], t, cam)
        img = Image.blend(prev, img, ease((t - cur["start"]) / xf))
    if cur.get("chapter"):
        img = img.copy(); chapter_card(img, cur["chapter"], t - cur["start"], cur.get("chapter_sub"))
    # flash bianco opzionale
    for sc in scenes:
        if not (sc.get("flash") or (sc["style"] == "photo" and sc.get("flash") is not False)):
            continue
        for c0 in montage_cuts(sc):
            if 0 <= t - c0 < 0.25:
                a = 1 - (t - c0) / 0.25
                img = Image.blend(img, Image.new("RGBA", (W, H), (255, 255, 255, 255)), a * 0.85)
    # crediti mappe (piccoli, in alto)
    st = cur["style"]
    credit = {"satellite": "Sentinel-2 cloudless by EOX (Copernicus 2016)",
              "street": "© OpenStreetMap contributors"}.get(st) or cur.get("credit")
    if credit and sb.get("crediti_a_schermo"):  # Khadim: i crediti vanno nella descrizione, non sul video
        img = img.copy()
        ImageDraw.Draw(img).text((W - 18, 14), credit, font=font(F_LABEL, 17), fill=(255, 255, 255, 170),
                                 anchor="ra", stroke_width=2, stroke_fill=(0, 0, 0, 120))
    return np.asarray(img.convert("RGB")).tobytes()


# ------------------------------------------------------------ effetti sonori (sintetizzati)
def _env(n, a=0.005, d=0.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)


def _bp(x, lo, hi):
    from scipy.signal import butter, sosfilt
    return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)


def sfx(name, dur=None):
    rng = np.random.default_rng(abs(hash(name)) % 2 ** 32)
    if name == "whoosh":
        d = dur or 0.6; n = int(SR * d); x = rng.standard_normal(n); out = np.zeros(n); seg = 256
        for i in range(0, n, seg):
            fr = i / n; fc = 250 + 2800 * math.sin(fr * math.pi) ** 1.5
            out[i:i + seg] = _bp(x[i:i + seg + 1000], fc * 0.5, min(fc * 1.8, 18000))[:len(out[i:i + seg])]
        env = np.sin(np.linspace(0, np.pi, n)) ** 1.6
        return out / (np.abs(out).max() + 1e-9) * env * 0.9
    if name == "pop":
        n = int(SR * 0.14); t = np.arange(n) / SR; f = 1100 * np.exp(-t * 30) + 280
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.002, 0.04) * 0.9
    if name == "tick":
        n = int(SR * 0.05); return _bp(rng.standard_normal(n), 2500, 6000) * _env(n, 0.001, 0.008) * 2
    if name == "boom":
        n = int(SR * 1.8); t = np.arange(n) / SR; f = 70 * np.exp(-t * 2) + 38
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.004, 0.5)
        x += _bp(rng.standard_normal(n), 60, 400) * _env(n, 0.002, 0.08) * 0.6
        return x * 0.95
    if name == "ding":
        n = int(SR * 1.4); t = np.arange(n) / SR
        return (np.sin(2 * np.pi * 1568 * t) + 0.5 * np.sin(2 * np.pi * 2349 * t) + 0.2 * np.sin(2 * np.pi * 3136 * t)) * _env(n, 0.002, 0.35) * 0.5
    if name == "coin":
        n = int(SR * 0.6); t = np.arange(n) / SR; x = np.zeros(n)
        for k, (f, s) in enumerate([(1976, 0), (2637, 0.08)]):
            a = int(s * SR); tt = t[: n - a]
            x[a:] += np.sin(2 * np.pi * f * tt) * _env(n - a, 0.001, 0.12)
        return x * 0.55
    if name == "car":
        d = dur or 2.5; n = int(SR * d); t = np.arange(n) / SR
        f = 55 + 25 * np.minimum(1, t / d * 1.5)
        x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.3 + _bp(rng.standard_normal(n), 80, 600) * 0.5
        x = _bp(x, 50, 900)
        env = np.minimum(1, t / 0.2) * np.minimum(1, (d - t) / 0.4)
        return x / (np.abs(x).max() + 1e-9) * env * 0.6
    if name == "riser":
        d = dur or 1.2; n = int(SR * d); t = np.arange(n) / SR
        f = 300 + 900 * (t / d) ** 2
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.3 + _bp(rng.standard_normal(n), 1500, 8000) * 0.4 * (t / d)
        return x * (t / d) ** 1.5 * 0.7
    if name == "page":
        n = int(SR * 0.5); x = _bp(rng.standard_normal(n), 800, 7000)
        return x * np.sin(np.linspace(0, np.pi, n)) ** 2 * 0.5
    raise ValueError(name)


def music(total):
    """Piano + pad leggeri, senza bassi (come la versione approvata per Campione)."""
    n = int(SR * total); out = np.zeros(n)
    prog = [[261.6, 329.6, 392.0], [220.0, 261.6, 329.6], [174.6, 220.0, 261.6], [196.0, 246.9, 293.7]]
    bar = 2.2
    for i in range(int(total / bar) + 1):
        ch = prog[i % 4]
        for j in range(4):
            s = int((i * bar + j * bar / 4) * SR)
            if s >= n:
                break
            m = min(n - s, int(SR * 1.6)); t = np.arange(m) / SR
            f = ch[j % 3] * (2 if j == 3 else 1)
            out[s:s + m] += (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 3) * 0.12
        a = int(i * bar * SR); b = min(n, a + int(bar * SR) + SR // 3); t = np.arange(b - a) / SR
        env = np.minimum(1, t / 0.5) * np.minimum(1, (bar + 0.33 - t) / 0.5).clip(0)
        for f in ch:
            out[a:b] += np.sin(2 * np.pi * f * t) * env * 0.04
    return out


def build_audio(sb, total, path):
    n = int(SR * (total + 1)); voice = np.zeros(n); fx = np.zeros(n)
    for sc in sb["scenes"]:
        if sc["audio"]:
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", sc["audio"], "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                 capture_output=True).stdout
            v = np.frombuffer(raw, np.float32); a = int(sc["start"] * SR); m = min(len(v), n - a)
            voice[a:a + m] += v[:m]
    vrms = np.sqrt(np.mean(voice[voice != 0] ** 2)) if voice.any() else 0.08

    def add(sig, t, db):
        a = int(t * SR); m = min(len(sig), n - a)
        if m > 0 and a >= 0:
            fx[a:a + m] += sig[:m] * vrms * 3.2 * 10 ** (db / 20)
    for sc in sb["scenes"]:
        s0 = sc["start"]
        if sc["style"] == "photo":
            for c0 in montage_cuts(sc):
                add(sfx("whoosh", 0.5), max(0, c0 - 0.15), -5)
        for c in sc.get("camera", []):
            if c[0] > 0 or sc is not sb["scenes"][0]:
                add(sfx("whoosh", min(1.0, (c[4] if len(c) > 4 else 0.9) * 0.8)), s0 + c[0], -6)
        for l in sc.get("labels", []):
            add(sfx("pop"), s0 + l["at"], -8)
        for d in sc.get("dots", []):
            add(sfx("pop"), s0 + d["at"], -7)
        for e in sc.get("icons", []):
            add(sfx("pop"), s0 + e["at"], -6)
        for c in sc.get("rings", []):
            add(sfx("ding" if c.get("pulse") else "tick"), s0 + c["at"], -10)
        for f in sc.get("fills", []):
            add(sfx("whoosh", 0.4), s0 + f["at"], -12)
        for r in sc.get("routes", []):
            add(sfx(r.get("sound", "tick"), r["dur"]) if r.get("sound") == "car" else sfx("riser", r["dur"]), s0 + r["at"], -9)
        if sc.get("chapter"):
            add(sfx("boom"), s0, -5)
        if "year" in sc:
            add(sfx("boom"), s0 + sc["year"]["at"], -4)
            add(sfx("page"), s0 + sc["year"]["at"], -10)
        for (tt, nm, db) in sc.get("sfx", []):
            add(sfx(nm), s0 + tt, db)
    add(sfx("whoosh", 0.5), 0.0, -6)
    mus = np.pad(music(n / SR), (0, n))[:n]; mus = mus / (np.abs(mus).max() + 1e-9) * vrms * 10 ** (-23 / 20) * 3
    mix = voice + fx + mus
    st = np.stack([mix, mix], 1).astype(np.float32)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), path], input=st.tobytes(), check=True)


# ------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("storyboard"); ap.add_argument("out"); ap.add_argument("--audio"); ap.add_argument("--preview", action="store_true")
    a = ap.parse_args()
    a.out = os.path.abspath(a.out); a.audio = os.path.abspath(a.audio) if a.audio else None
    sb = json.load(open(a.storyboard, encoding="utf-8"))
    os.chdir(os.path.dirname(os.path.abspath(a.storyboard)))  # foto e file relativi allo storyboard
    global W, H
    if sb.get("format") == "16:9":
        W, H = 1920, 1080
    sb.setdefault("geoms", {})
    if any(sc["style"] == "vintage" for sc in sb["scenes"]):
        sb["geoms"].setdefault("europe", {"file": "europe_parts.geojson", "parts": True})
    load_geoms(sb["geoms"])
    total = timeline(sb, a.audio); keys = cam_keys(sb); nfr = int(total * FPS)
    # scarica i tasselli necessari
    need = set()
    for fi in range(0, nfr):
        t = fi / FPS; cam = cam_at(keys, t)
        for sc in sb["scenes"]:
            if sc["style"] in SOURCES and sc["start"] - 0.5 <= t <= sc["start"] + sc["dur"] + 0.5:
                need.update(tiles_for(sc["style"], cam)[2])
    need = [n_ for n_ in need if not os.path.exists(tile_path(*n_))]
    print("tasselli da scaricare:", len(need), flush=True)
    with ThreadPoolExecutor(int(os.environ.get("TILE_THREADS", "12"))) as ex:
        list(ex.map(fetch_tile, need))
    if a.preview:
        ts = [0.2, 1.5, 3.0] + [sc["start"] + x for sc in sb["scenes"] for x in (0.15, sc["dur"] * 0.5, sc["dur"] - 0.1)]
        for tt in ts:
            Image.frombytes("RGB", (W, H), render_frame((int(tt * FPS), sb, keys))).save(f"prev_{tt:05.2f}.png")
        print("preview", total); return
    # crediti per la descrizione di YouTube
    cr = []
    st = {sc["style"] for sc in sb["scenes"]}
    if "satellite" in st:
        cr.append("Immagini satellitari: Sentinel-2 cloudless by EOX IT Services GmbH (contiene dati Copernicus Sentinel modificati 2016), CC BY 4.0")
    if "street" in st:
        cr.append("Mappe stradali: © OpenStreetMap contributors (openstreetmap.org/copyright)")
    if "vintage" in st:
        cr.append("Confini: Natural Earth, openpolis, swisstopo")
    for sc in sb["scenes"]:
        for c in [sc.get("credit")] + [ph.get("credit") for ph in sc.get("photos", [])]:
            if c and c not in cr:
                cr.append(c)
    open(os.path.splitext(a.out)[0] + "_crediti.txt", "w", encoding="utf-8").write("Crediti\n" + "\n".join(cr) + "\n")
    audio_path = os.path.splitext(a.out)[0] + "_mix.wav"
    build_audio(sb, total, audio_path)
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-i", audio_path, "-c:v", "libx264", "-preset", "veryfast", "-crf", str(sb.get("crf", 18)),
                          *(["-maxrate", sb["maxrate"], "-bufsize", sb["maxrate"].replace("k", "") + "0k"] if sb.get("maxrate") else []),
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", a.out],
                         stdin=subprocess.PIPE)
    with Pool(2) as pool:
        for i, buf in enumerate(pool.imap(render_frame, ((f, sb, keys) for f in range(nfr)), chunksize=4)):
            p.stdin.write(buf)
            if i % 90 == 0:
                print(f"frame {i}/{nfr}", flush=True)
    p.stdin.close(); p.wait()
    print("OK", a.out, f"{total:.1f}s")


if __name__ == "__main__":
    main()
