#!/bin/bash
# Uso: bash sistema/ggt2/build.sh storyboard.json voce.wav uscita.mp4 [cartella_lavoro]
# Anteprima (fotogrammi): node sistema/ggt2/render_map.mjs storyboard.json lavoro --still 2,9,15
set -e
D="$(cd "$(dirname "$0")" && pwd)"
SB="$(realpath "$1")"; VOICE="$(realpath "$2")"; OUT="$(realpath -m "$3")"; WORK="$(realpath -m "${4:-$(dirname "$OUT")/lavoro_ggt2}")"
mkdir -p "$WORK"
node "$D/render_map.mjs" "$SB" "$WORK"
for id in $(python3 -c "import json,sys;print(' '.join(p['id'] for p in json.load(open(sys.argv[1]))['parts'] if p['type']=='terrain3d'))" "$SB"); do
  node "$D/terrain3d.mjs" "$SB" "$WORK" "$id"
done
python3 "$D/finish.py" "$SB" "$WORK" "$VOICE" "$OUT"
