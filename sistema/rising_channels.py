"""Canali nuovi della nicchia che stanno andando virali (Shorts). Era lo "Script A" del prompt dell'attività degli Shorts.
Uso: python3 sistema/rising_channels.py --known known.txt --out rising.md"""
import argparse, json, re, statistics, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
QUERIES = ['geography shorts', 'map shorts facts', 'strange borders', 'why is this country', 'country facts shorts',
    'history map shorts', 'enclave exclave', "geography facts you didn't know", 'map animation shorts',
    'difference between countries', 'smallest country', 'border dispute shorts', 'geopolitics shorts map',
    'curiosità geografia', 'confini strani', 'storia mappa', 'perché questo paese', 'mappe curiosità shorts',
    'geografia shorts italia', "storia d'italia shorts"]
def run(args, timeout=150):
    try: return subprocess.run(['yt-dlp', *args], capture_output=True, text=True, timeout=timeout).stdout
    except subprocess.TimeoutExpired: return ''
def search(q, n=40):
    found = {}
    for line in run(['--flat-playlist', '-j', f'ytsearch{n}:{q}']).splitlines():
        try: d = json.loads(line)
        except json.JSONDecodeError: continue
        h = d.get('uploader_id') or ''
        if h.startswith('@'): found[h] = d.get('channel') or h
    return found
def profile(handle):
    out = run(['--flat-playlist', '-J', '--playlist-end', '60', f'https://www.youtube.com/{handle}/shorts'])
    try: d = json.loads(out)
    except json.JSONDecodeError: return None
    if not isinstance(d, dict): return None
    ents = [e for e in d.get('entries') or [] if isinstance(e, dict) and e.get('view_count')]
    if len(ents) < 4: return None
    views = [e['view_count'] for e in ents]
    subs = d.get('channel_follower_count') or 0
    med = statistics.median(views); recent = statistics.median(views[:10])
    top = max(ents, key=lambda e: e['view_count'])
    young = len(views) < 60; vps = med / subs if subs else 0
    score = round((recent / 1000) ** 0.5 * (1 + min(vps, 5)) * (1.5 if young else 1), 1)
    return {'handle': handle, 'name': d.get('channel') or handle, 'subs': subs, 'shorts': len(views) if young else '60+',
            'recent_median': int(recent), 'max': top['view_count'], 'views_per_sub': round(vps, 2),
            'top': (top.get('title') or '')[:90], 'top_url': f"https://www.youtube.com/shorts/{top.get('id')}", 'score': score}
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--known'); ap.add_argument('--out', default='rising.md')
    ap.add_argument('--min-recent', type=int, default=20000); ap.add_argument('--max-subs', type=int, default=500000)
    a = ap.parse_args()
    known = {l.strip().lower() for l in open(a.known) if l.strip()} if a.known else set()
    cands = {}
    with ThreadPoolExecutor(6) as ex:
        for res in ex.map(search, QUERIES): cands.update(res)
    cands = [h for h in cands if h.lower() not in known]
    with ThreadPoolExecutor(8) as ex: profs = [p for p in ex.map(profile, cands) if p]
    niche = re.compile(r'geograph|map|countr|paes|border|confin|stori|histor|world|mondo|flag|bandier|nation|nazion|city|citt|island|isol|war|guerr|geo|globe|terra', re.I)
    rising = sorted((p for p in profs if p['recent_median'] >= a.min_recent and p['subs'] <= a.max_subs and p['max'] >= 100000
                     and niche.search(p['name'] + ' ' + p['handle'] + ' ' + p['top'])), key=lambda p: p['score'], reverse=True)
    json.dump(rising, open(a.out.rsplit('.', 1)[0] + '.json', 'w'), indent=1, ensure_ascii=False)
    with open(a.out, 'w') as f:
        for p in rising[:30]: f.write(json.dumps(p, ensure_ascii=False) + '\n')
    print(f'{len(cands)} candidates, {len(profs)} profiled, {len(rising)} rising -> {a.out}')
if __name__ == '__main__': sys.exit(main())
