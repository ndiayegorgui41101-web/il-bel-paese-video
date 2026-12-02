#!/bin/bash
# Prepara l'ambiente (cloud o Mac). Si può rilanciare: scarica solo quello che manca.
set -e
cd "$(dirname "$0")/../data"
pip install --break-system-packages -q geopandas shapely pycairo scipy pillow yt-dlp 2>/dev/null || pip install -q geopandas shapely pycairo scipy pillow yt-dlp
NE=https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson
OP=https://raw.githubusercontent.com/openpolis/geojson-italy/master/geojson
get() { [ -s "$1" ] || curl -sL -o "$1" "$2"; }
get countries.geojson $NE/ne_10m_admin_0_countries.geojson
get lakes.geojson     $NE/ne_10m_lakes.geojson
get lakes_eu.geojson  $NE/ne_10m_lakes_europe.geojson
get admin1.geojson    $NE/ne_10m_admin_1_states_provinces.geojson
get regioni.geojson   $OP/limits_IT_regions.geojson
get province.geojson  $OP/limits_IT_provinces.geojson
get comuni.geojson    $OP/limits_IT_municipalities.geojson
get nuts2.geojson     https://gisco-services.ec.europa.eu/distribution/v2/nuts/geojson/NUTS_RG_10M_2021_4326_LEVL_2.geojson  # regioni europee (Eurostat NUTS 2)
# caratteri del motore (Google Fonts, licenza OFL)
mkdir -p ../.cache/fonts
GFR=https://raw.githubusercontent.com/google/fonts/main/ofl
get ../.cache/fonts/Poppins-Bold.ttf     $GFR/poppins/Poppins-Bold.ttf
get ../.cache/fonts/CrimsonText-Bold.ttf $GFR/crimsontext/CrimsonText-Bold.ttf
command -v ffmpeg >/dev/null || echo "ATTENZIONE: manca ffmpeg"
echo "setup ok"
