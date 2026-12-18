"""Shorts virali dei canali seguiti, ordinati per quante volte battono la mediana del loro canale. Era lo "Script B" del prompt.
Uso: python3 sistema/viral_finder.py --yt @a,@b --tt c,d --out viral.md  (handle da "Canali da seguire")"""
import argparse, json, statistics, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
YT = ['@geoglobetales', '@RealLifeLore', '@geopop', '@FactSpark', '@GeographyByGeoff']
TT = ['geoglobetales', 'geopop.it']
def ytdlp(url, n):
    try: out = subprocess.run(['yt-dlp', '--flat-playlist', '-j', '--playlist-end', str(n), url], capture_output=True, text=True, timeout=150).stdout
    except subprocess.TimeoutExpired: return []
    rows = []
    for line in out.splitlines():
        try: rows.append(json.loads(line))
        except json.JSONDecodeError: pass
    return rows
def channel(platform, handle, n):
    url = f'https://www.youtube.com/{handle}/shorts' if platform == 'YT' else f'https://www.tiktok.com/@{handle}'
    vids = [v for v in ytdlp(url, n) if v.get('view_count')]
    if len(vids) < 5: return []
    med = statistics.median(v['view_count'] for v in vids)
    out = []
    for v in vids:
        vid = v.get('id')
        link = f'https://www.youtube.com/shorts/{vid}' if platform == 'YT' else f'https://www.tiktok.com/@{handle}/video/{vid}'
        out.append({'platform': platform, 'channel': handle, 'title': (v.get('title') or v.get('description') or '').strip()[:110],
                    'views': v['view_count'], 'median': int(med), 'score': round(v['view_count'] / max(med, 1), 1), 'url': link})
    return out
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--per', type=int, default=30); ap.add_argument('--min-score', type=float, default=2.5)
    ap.add_argument('--min-views', type=int, default=50000); ap.add_argument('--out', default='viral.md')
    ap.add_argument('--yt', help='handle YouTube separati da virgola'); ap.add_argument('--tt', help='handle TikTok separati da virgola')
    a = ap.parse_args()
    yt = a.yt.split(',') if a.yt else YT; tt = a.tt.split(',') if a.tt else TT
    jobs = [('YT', h.strip()) for h in yt if h.strip()] + [('TT', h.strip().lstrip('@')) for h in tt if h.strip()]
    with ThreadPoolExecutor(6) as ex: rows = [r for res in ex.map(lambda j: channel(j[0], j[1], a.per), jobs) for r in res]
    hits = sorted((r for r in rows if r['score'] >= a.min_score and r['views'] >= a.min_views), key=lambda r: (r['score'], r['views']), reverse=True)
    json.dump(hits, open(a.out.rsplit('.', 1)[0] + '.json', 'w'), indent=1, ensure_ascii=False)
    with open(a.out, 'w') as f:
        for h in hits[:40]: f.write(json.dumps(h, ensure_ascii=False) + '\n')
    print(f'{len(rows)} videos, {len(hits)} outliers')
if __name__ == '__main__': sys.exit(main())
