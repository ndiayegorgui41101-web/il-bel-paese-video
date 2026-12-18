#!/bin/bash
# Prepara il motore ggt2 (stile GeoGlobeTales). Si lancia una volta per container: bash sistema/ggt2/setup.sh
set -e
D="$(cd "$(dirname "$0")" && pwd)"; cd "$D"
if [ ! -d mapcast/.git ]; then
  git clone -q https://github.com/21prnv/mapcast.git mapcast
  git -C mapcast checkout -q 3bef8e84f2f26aedddf3d3d47b2436d85ab24abe
  git -C mapcast apply "$D/mapcast.patch"
fi
(cd mapcast && npm ci --silent)
[ -d node_modules/maplibre-gl ] || npm i --silent --no-save maplibre-gl@6.22.0 playwright pngjs
npx --yes playwright install chromium >/dev/null 2>&1 || true
pip install -q --break-system-packages faster-whisper opencv-python-headless pillow numpy 2>/dev/null || true
# effetti sonori (libreria gratuita vidIQ), ospitati nell'archivio dei media
mkdir -p sfx
for f in $(python3 -c "import json;d=json.load(open('sfx.json'));print(' '.join(sorted({i[0] for k,v in d.items() if not k.startswith('_') for i in v})))"); do
  [ -s "sfx/$f.wav" ] || curl -sfL -o "sfx/$f.wav" "https://raw.githubusercontent.com/ndiayegorgui41101-web/il-bel-paese-media/main/sfx/$f.wav" || echo "manca effetto $f"
done
echo "ggt2 pronto"
