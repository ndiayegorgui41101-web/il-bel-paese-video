"""Tempi delle parole della voce (faster-whisper). Uso: python3 parole.py voce.wav cartella_lavoro"""
import json, os, subprocess, sys
import numpy as np
voice, work = sys.argv[1], sys.argv[2]
os.makedirs(work, exist_ok=True)
from faster_whisper import WhisperModel
raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', voice, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
segs, _ = WhisperModel('small', device='cpu', compute_type='int8').transcribe(a, language='it', word_timestamps=True)
words = [dict(w=w.word.strip(), s=round(w.start, 2), e=round(w.end, 2)) for s in segs for w in s.words]
json.dump(words, open(os.path.join(work, 'words.json'), 'w'), ensure_ascii=False)
print(' '.join(f"{w['w']}@{w['s']}" for w in words))
print('durata voce:', round(len(a) / 16000, 2), 's')
