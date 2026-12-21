#!/bin/bash
# Prepara il motore ggt2 (stile GeoGlobeTales). Si lancia una volta per container: bash sistema/ggt2/setup.sh
# Funziona anche dove i siti delle mappe sono bloccati: mappe, rilievo ed effetti arrivano dall'archivio
# GitHub il-bel-paese-media (cartelle cache/ e sfx/).
set -e
D="$(cd "$(dirname "$0")" && pwd)"; cd "$D"
ROOT="$(cd "$D/../.." && pwd)"
if [ ! -d mapcast/.git ]; then
  git clone -q https://github.com/21prnv/mapcast.git mapcast
  git -C mapcast checkout -q 3bef8e84f2f26aedddf3d3d47b2436d85ab24abe
  git -C mapcast apply "$D/mapcast.patch"
fi
(cd mapcast && npm ci --silent)
[ -d node_modules/maplibre-gl ] || npm i --silent --no-save maplibre-gl@6.22.0 playwright pngjs
# Chromium: va bene anche quello di sistema (/usr/bin/google-chrome); il download serve solo se manca
if ! ls /usr/bin/google-chrome /usr/bin/chromium /usr/bin/chromium-browser >/dev/null 2>&1; then
  npx --yes playwright install chromium >/dev/null 2>&1 || echo "ATTENZIONE: Chromium non scaricato e nessun Chrome di sistema"
fi
pip install -q --break-system-packages faster-whisper opencv-python-headless pillow numpy 2>/dev/null || true

# archivio dei media (mappe, rilievo, effetti): cerca un clone già fatto, altrimenti lo clona
MEDIA="${MEDIA:-}"
for p in "$ROOT/../il-bel-paese-media" "$HOME/il-bel-paese-media" /home/claude/il-bel-paese-media "$ROOT/il-bel-paese-media"; do
  [ -z "$MEDIA" ] && [ -d "$p/.git" ] && MEDIA="$(cd "$p" && pwd)"
done
if [ -z "$MEDIA" ]; then
  MEDIA="$D/media"; [ -d "$MEDIA/.git" ] || GIT_LFS_SKIP_SMUDGE=1 git clone -q --depth 1 --filter=blob:none --sparse https://github.com/ndiayegorgui41101-web/il-bel-paese-media "$MEDIA"
  git -C "$MEDIA" sparse-checkout set cache sfx >/dev/null 2>&1 || true
fi
echo "archivio media: $MEDIA"
# mappe satellitari e Natural Earth per mapcast
MC_CACHE="${MAPCAST_CACHE:-$HOME/.cache/mapcast}"; mkdir -p "$MC_CACHE"
[ -d "$MEDIA/cache/mapcast" ] && cp -rn "$MEDIA/cache/mapcast/." "$MC_CACHE/" && echo "mappe: $(find "$MC_CACHE/tiles" -type f | wc -l) tessere"
# rilievo e fondali per il 3D
mkdir -p cache3d; [ -d "$MEDIA/cache/terrain3d" ] && cp -n "$MEDIA/cache/terrain3d/"* cache3d/ 2>/dev/null; echo "rilievo: $(ls cache3d | wc -l) tessere"
# effetti sonori
mkdir -p sfx; cp -n "$MEDIA/sfx/"*.wav sfx/ 2>/dev/null || true
for f in $(python3 -c "import json;d=json.load(open('sfx.json'));print(' '.join(sorted({i[0] for k,v in d.items() if not k.startswith('_') for i in v})))"); do
  [ -s "sfx/$f.wav" ] || curl -sfL -o "sfx/$f.wav" "https://raw.githubusercontent.com/ndiayegorgui41101-web/il-bel-paese-media/main/sfx/$f.wav" || echo "manca effetto $f"
done
echo "ggt2 pronto"
