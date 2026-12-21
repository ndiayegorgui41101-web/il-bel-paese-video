"""Tempi delle parole della voce -> lavoro/words.json (serve per lo storyboard e per i sottotitoli).
Uso: python3 parole.py voce.wav cartella_lavoro [--scene cartella_audio testi.txt]
- Con faster-whisper (modello scaricato da Hugging Face) trascrive la voce.
- Con --scene (cartella con s001.mp3, s002.mp3... e testi.txt con il testo di ogni scena, una riga per scena,
  nello stesso ordine) calcola i tempi dai file delle scene, senza modello: si usa da solo se Whisper non
  è disponibile (rete chiusa) oppure con --senza-whisper. Le parole sono quelle del copione, quindi i
  sottotitoli escono già scritti giusti.
"""
import json, os, re, subprocess, sys
import numpy as np

def durata(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)

def parlato(f):
    """inizio e fine del parlato nel file (salta i silenzi ai bordi)"""
    out = subprocess.run(['ffmpeg', '-i', f, '-af', 'silencedetect=noise=-40dB:d=0.15', '-f', 'null', '-'], capture_output=True, text=True).stderr
    d = durata(f); st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', out)]; en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', out)]
    a = en[0] if st and st[0] < 0.05 and en else 0.0
    b = st[-1] if st and (not en or len(st) > len(en) or en[-1] >= d - 0.05) and st[-1] > a else d
    return a, b, d

def da_scene(cartella, testi):
    files = sorted(f for f in os.listdir(cartella) if re.match(r's\d+\.(mp3|wav)$', f))
    righe = [l.strip() for l in open(testi, encoding='utf-8') if l.strip()]
    if len(files) != len(righe):
        sys.exit(f'{len(files)} file audio ma {len(righe)} righe in {testi}: devono essere uguali')
    words, t0 = [], 0.0
    for f, riga in zip(files, righe):
        a, b, d = parlato(os.path.join(cartella, f))
        parole = riga.split()
        pesi = np.array([len(p) + 2 for p in parole], float)  # parole lunghe durano di più; +2 per lo spazio
        pesi += np.array([3 if p[-1:] in ',;:' else 6 if p[-1:] in '.!?…' else 0 for p in parole])  # pausa dopo la punteggiatura
        cum = np.concatenate([[0], np.cumsum(pesi)]) / pesi.sum() * (b - a) + a
        for i, p in enumerate(parole):
            words.append(dict(w=p, s=round(t0 + cum[i], 2), e=round(t0 + cum[i + 1] - (0.06 if i + 1 < len(parole) else 0), 2)))
        t0 += d
    return words, t0

def con_whisper(voice):
    from faster_whisper import WhisperModel
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', voice, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    segs, _ = WhisperModel('small', device='cpu', compute_type='int8').transcribe(a, language='it', word_timestamps=True)
    return [dict(w=w.word.strip(), s=round(w.start, 2), e=round(w.end, 2)) for s in segs for w in s.words], len(a) / 16000

def main():
    voice, work = sys.argv[1], sys.argv[2]
    os.makedirs(work, exist_ok=True)
    scene = sys.argv[sys.argv.index('--scene') + 1: sys.argv.index('--scene') + 3] if '--scene' in sys.argv else None
    words = None
    if '--senza-whisper' not in sys.argv:
        try: words, tot = con_whisper(voice)
        except Exception as e: print('Whisper non disponibile:', str(e)[:120])
    if words is None:
        if not scene: sys.exit('Serve --scene cartella_audio testi.txt per calcolare i tempi senza Whisper')
        words, tot = da_scene(*scene)
        print('tempi calcolati dai file delle scene (senza Whisper)')
    json.dump(words, open(os.path.join(work, 'words.json'), 'w'), ensure_ascii=False)
    print(' '.join(f"{w['w']}@{w['s']}" for w in words))
    print('durata voce:', round(tot, 2), 's')

if __name__ == '__main__':
    main()
