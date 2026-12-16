#!/bin/bash
# SEVIRI Dust RGB (EUMETView WMS, sans compte) toutes les 15 min, DE JOUR (05:00–16:45 UTC), région de Bodélé seulement :
# 14–19° N, 14–20° E, 180×150 pixels (0,033°, même résolution que seviri_horaire.sh) — test du décalage dû à la cadence horaire (10/12/2026).
#   seviri_15min.sh AAAA-MM-JJ AAAA-MM-JJ   (début inclus, fin exclue)  ->  ../donnees/seviri_15min/dust15_AAAA-MM-JJ_HHMM.png
D="$(cd "$(dirname "$0")/.." && pwd)"/donnees/seviri_15min
mkdir -p "$D"
d=$1
while [ "$d" != "$2" ]; do
  for h in $(seq -w 5 16); do
    for m in 00 15 30 45; do
      f=$D/dust15_${d}_${h}${m}.png
      [ -s "$f" ] && file "$f" | grep -q PNG && continue
      for essai in 1 2 3; do
        curl -s -m 90 "https://view.eumetsat.int/geoserver/ows?SERVICE=WMS&REQUEST=GetMap&VERSION=1.3.0&LAYERS=msg_fes:rgb_dust&STYLES=&CRS=EPSG:4326&BBOX=14,14,19,20&WIDTH=180&HEIGHT=150&FORMAT=image/png&TIME=${d}T${h}:${m}:00Z" -o "$f"
        file "$f" | grep -q PNG && break; rm -f "$f"; sleep 10
      done
    done
  done
  d=$(date -I -d "$d + 1 day")
done
echo "fini $1 → $2 : $(ls $D/dust15_*.png | wc -l) images au total"
