"""Chiude uno Short ggt2: parti 3D e cartoon, sottotitoli, effetti sonori automatici, mix e video finale.
Uso: python3 finish.py storyboard.json cartella_lavoro voce.wav uscita.mp4 [--solo-audio]
Le parti globe/map/paper devono essere già in cartella_lavoro (render_map.mjs), le 3D in raw3d_<id>.mp4 (terrain3d.mjs).
"""
import json, math, os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS, SR = 1080, 1920, 30, 44100
FONT = os.path.join(os.environ.get('MAPCAST', os.path.join(HERE, 'mapcast')), 'assets/fonts/Montserrat.ttf')
_fc = {}
def font(size, weight=800):
    k = (size, weight)
    if k not in _fc:
        f = ImageFont.truetype(FONT, size)
        try: f.set_variation_by_axes([weight])
        except Exception: pass
        _fc[k] = f
    return _fc[k]
back = lambda t: 1 + 2.4 * (t - 1) ** 3 + 1.4 * (t - 1) ** 2
COL = {'dark': (29, 29, 29), 'red': (198, 40, 40), 'blue': (47, 111, 219), 'green': (47, 166, 90), 'orange': (232, 131, 58)}

def ff(*args):
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', *args], check=True)
def dur(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)

# ---------- parole e sottotitoli ----------
def words_and_subs(sb, work, voice):
    wpath, spath = os.path.join(work, 'words.json'), os.path.join(work, 'subs.json')
    if not os.path.exists(wpath):
        from faster_whisper import WhisperModel
        raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', voice, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
        a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
        m = WhisperModel('small', device='cpu', compute_type='int8')
        segs, _ = m.transcribe(a, language=sb.get('lingua', 'it'), word_timestamps=True)
        words = [dict(w=w.word.strip(), s=round(w.start, 2), e=round(w.end, 2)) for s in segs for w in s.words]
        json.dump(words, open(wpath, 'w'), ensure_ascii=False)
    words = json.load(open(wpath))
    groups, cur = [], []
    for i, x in enumerate(words):
        cur.append(x)
        end = x['w'][-1:] in ',.!?…:;' or len(cur) >= 3 or (i + 1 < len(words) and words[i + 1]['s'] - x['e'] > 0.25)
        if end: groups.append(cur); cur = []
    if cur: groups.append(cur)
    subs = []
    for g in groups:
        txt = ' '.join(x['w'].strip() for x in g)
        for a, b in (sb.get('subs_fix') or {}).items(): txt = txt.replace(a, b)
        subs.append(dict(text=txt, g0=g[0]['s'], g1=g[-1]['e']))
    for a, b in zip(subs, subs[1:]): a['g1'] = min(b['g0'] - 0.02, a['g1'] + 0.4)
    json.dump(subs, open(spath, 'w'), ensure_ascii=False)
    return subs

# ---------- testo in sovrimpressione (PIL) ----------
def draw_screen(img, els, g, part_start):
    d = ImageDraw.Draw(img)
    for e in els:
        if g < e['t'] or (e.get('t1') is not None and g > e['t1']): continue
        p = min(1, (g - e['t']) / 0.28)
        if e.get('t1') is not None: p = min(p, (e['t1'] - g) / 0.22)
        if p <= 0: continue
        x, y = e.get('xy', [W / 2, 400])
        k = e['k']
        if k == 'title':
            s = 0.85 + 0.15 * back(min(1, (g - e['t']) / 0.35)); f = font(int(e.get('size', 120) * s))
            d.text((x, e.get('y', y)), e['text'], font=f, fill=(255, 255, 255, int(255 * p)), anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0, int(90 * p)))
        elif k == 'box':
            s = back(min(1, p)); f = font(max(8, int(e.get('size', 56) * s)))
            tw = f.getlength(e['text']); bw, bh = tw + 28 * s, e.get('size', 56) * 1.18 * s
            c = COL.get(e.get('color', 'dark'), (29, 29, 29))
            d.rounded_rectangle([x - bw / 2, y - bh / 2, x + bw / 2, y + bh / 2], radius=10 * s, fill=c + (255,), outline=(255, 255, 255, 255), width=max(1, int(4 * s)))
            d.text((x, y + 2), e['text'], font=f, fill='white', anchor='mm')
        elif k in ('say', 'name'):  # battuta dei personaggi o nome: bianco grassetto con contorno scuro
            s = back(min(1, p)) if k == 'say' else 1; f = font(max(8, int(e.get('size', 56) * s)))
            text, hl = e['text'], e.get('hl')
            d.text((x, y), text, font=f, fill='white', anchor='mm', stroke_width=7, stroke_fill=(20, 20, 20))
            if hl and hl in text:
                tw = f.getlength(text); x0 = x - tw / 2 + f.getlength(text[:text.index(hl)])
                d.text((x0, y), hl, font=f, fill=(255, 214, 10), anchor='lm', stroke_width=7, stroke_fill=(20, 20, 20))
    return img

def subs_on(img, subs, g):
    cur = [s for s in subs if s['g0'] - 0.05 <= g < s['g1'] + 0.05]
    if not cur: return img
    band = img.crop((0, 1300, W, 1460)).convert('RGBA')
    sh = Image.new('RGBA', band.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((W / 2, 80), cur[0]['text'], font=font(44, 600), fill=(0, 0, 0, 230), anchor='mm')
    sh = sh.filter(ImageFilter.GaussianBlur(6)); band = Image.alpha_composite(band, sh)
    ImageDraw.Draw(band).text((W / 2, 80), cur[0]['text'], font=font(44, 600), fill='white', anchor='mm')
    img.paste(band.convert('RGB'), (0, 1300)); return img

# ---------- cartoon ----------
def cartoon(P, work, sbdir):
    base = cv2.imread(os.path.join(sbdir, P['image']))
    base = cv2.resize(base, (W, H)) if base.shape[:2] != (H, W) else base
    out = os.path.join(work, f"part_{P['id']}.mp4")
    pr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    zx, zy = P.get('zoom_to', [0.45, 0.42]); zmax = P.get('zoom', 0.08)
    shakes = [l['t'] for l in P.get('elements', []) if l['k'] == 'say' and l.get('hl')]
    for i in range(round(P['dur'] * FPS)):
        t = i / FPS; z = 1 + zmax * t / P['dur']; cx, cy = W * zx, H * zy
        M = np.float32([[z, 0, cx - cx * z], [0, z, cy - cy * z]])
        for s in shakes:
            if 0 < P['start'] + t - s < 0.25: M[0, 2] += math.sin(t * 90) * 6
        fr = cv2.warpAffine(base, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        pr.stdin.write(fr.tobytes())
    pr.stdin.close(); pr.wait()

# ---------- effetti sonori ----------
def sfx_events(sb):
    lib = json.load(open(os.path.join(HERE, 'sfx.json')))
    ev = []
    def add(kind, t):
        for item in lib.get(kind, []):
            name, db = item[0], item[1]; off = item[2] if len(item) > 2 else 0; cut = item[3] if len(item) > 3 else None
            ev.append((t + off, name, db, cut))
    for P in sb['parts']:
        add(P['type'] if P['type'] in lib else 'map', P['start'] - (0 if P['start'] == 0 else 0.15))
        for k in P.get('cam', [])[1:]:  # ogni nuova tappa della camera: whoosh di zoom
            if k[1] != 'prev': add('zoom', P['start'] + max(0, k[0] - 1.2))
        for e in P.get('elements', []):
            if e.get('sfx') is False: continue
            kind = e.get('sfx') or ('impact' if e.get('impact') else 'say_hl' if e['k'] == 'say' and e.get('hl') else e['k'])
            if kind in lib: add(kind, e['t'] if e['k'] != 'line' else e['t'] - 0.1)
            if e['k'] == 'line' and e.get('label'): add('box', e.get('label_t', e['t'] + 0.1))
    ev.sort()
    # niente due effetti dello stesso tipo a meno di 0,12 s
    clean = []
    for x in ev:
        if clean and x[1] == clean[-1][1] and x[0] - clean[-1][0] < 0.12: continue
        clean.append(x)
    return clean

def load_wav(name):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', os.path.join(HERE, 'sfx', name + '.wav'), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.float32).copy(); return a / (np.max(np.abs(a)) + 1e-9)

def mix(sb, work, voice, total):
    ev = sfx_events(sb)
    m = np.zeros(int(SR * total) + SR, np.float32)
    for t0, name, db, cut in ev:
        a = load_wav(name)
        if cut: a = a[:int(cut * SR)]; f = min(len(a), int(0.3 * SR)); a[-f:] *= np.linspace(1, 0, f)
        i = max(0, int(t0 * SR)); j = min(len(m), i + len(a)); m[i:j] += a[:j - i] * 10 ** (db / 20)
    m = np.clip(m / max(1, np.max(np.abs(m)) / 0.95), -1, 1)
    sfxw = os.path.join(work, 'sfx.wav')
    import wave
    w = wave.open(sfxw, 'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes()); w.close()
    out = os.path.join(work, 'mix.wav')
    fade = max(0, total - 0.4)
    ff('-i', voice, '-i', sfxw, '-filter_complex',
       f"[0:a]atrim=0:{total},loudnorm=I=-14:TP=-1.5:LRA=9,aresample={SR}[v];[1:a]loudnorm=I=-24:TP=-3,aresample={SR},aformat=channel_layouts=stereo[s];"
       f"[v][s]amix=inputs=2:normalize=0:duration=longest,atrim=0:{total},afade=t=out:st={fade}:d=0.4,alimiter=limit=0.95[a]",
       '-map', '[a]', '-ar', str(SR), out)
    print(len(ev), 'effetti =', round(len(ev) / total * 60), 'al minuto')
    return out

# ---------- montaggio ----------
def main():
    sbp, work, voice, outp = sys.argv[1:5]
    solo_audio = '--solo-audio' in sys.argv
    sb = json.load(open(sbp)); sbdir = os.path.dirname(os.path.abspath(sbp))
    t = 0
    for P in sb['parts']: P['start'] = t; t += P['dur']
    total = t
    subs = words_and_subs(sb, work, voice)
    if not solo_audio:
        for P in sb['parts']:
            if P['type'] == 'cartoon': cartoon(P, work, sbdir)
            if P['type'] == 'terrain3d':
                raw = os.path.join(work, f"raw3d_{P['id']}.mp4"); d = dur(raw)
                ff('-i', raw, '-vf', f"setpts=PTS*{P['dur'] / d},minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1", '-t', str(P['dur']),
                   '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', os.path.join(work, f"part_{P['id']}.mp4"))
        # concatena e aggiunge sottotitoli + testi delle parti 3D/cartoon in un solo passaggio
        lst = os.path.join(work, 'parts.txt')
        open(lst, 'w').write(''.join(f"file 'part_{P['id']}.mp4'\n" for P in sb['parts']))
        ff('-f', 'concat', '-safe', '0', '-i', lst, '-vf', f'fps={FPS},format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', os.path.join(work, 'concat.mp4'))
        cap = cv2.VideoCapture(os.path.join(work, 'concat.mp4'))
        vid = os.path.join(work, 'video.mp4')
        pr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                               '-c:v', 'libx264', '-preset', 'medium', '-crf', str(sb.get('crf', 20)), '-maxrate', sb.get('maxrate', '6000k'), '-bufsize', '12000k',
                               '-pix_fmt', 'yuv420p', vid], stdin=subprocess.PIPE)
        screen = [(P, P.get('elements', [])) for P in sb['parts'] if P['type'] in ('terrain3d', 'cartoon')]
        i = 0
        while True:
            ok, fr = cap.read()
            if not ok: break
            g = i / FPS
            img = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB))
            for P, els in screen:
                if P['start'] <= g < P['start'] + P['dur'] and els:
                    rgba = img.convert('RGBA'); ov = Image.new('RGBA', img.size, (0, 0, 0, 0))
                    draw_screen(ov, els, g, P['start']); img = Image.alpha_composite(rgba, ov).convert('RGB')
            if sb.get('captions', True): img = subs_on(img, subs, g)
            pr.stdin.write(np.asarray(img).tobytes()); i += 1
        pr.stdin.close(); pr.wait()
    audio = mix(sb, work, voice, total)
    ff('-i', os.path.join(work, 'video.mp4'), '-i', audio, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', outp)
    print('fatto', outp, round(dur(outp), 2), 's')

if __name__ == '__main__':
    main()
