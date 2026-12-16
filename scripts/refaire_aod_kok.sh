#!/bin/bash
# Recalcul des AOD de WRF avec l'optique de Kok (amendement B du 13/12/2026) et des critères qui en dépendent.
# Les anciens fichiers sont gardés dans <run>/ancienne_optique/. Le critère 9 (masse) n'est pas concerné.
cd "$(dirname "$0")"; PY=~/mon_env/bin/python; R=..
while read run nom deb fin; do
  d=$R/$run; [ -d "$d" ] || { echo "absent $d"; continue; }
  echo "=== $(date +%T) $run"
  mkdir -p $d/ancienne_optique
  for f in aod_poussiere_d01.nc aod_poussiere_d02.nc aod_poussiere_ndjamena_d01.csv aod_poussiere_ndjamena_d02.csv analyse.out analyse_$nom.csv batterie.md batterie.json batterie.out critere8.md critere8.out fig_analyse_$nom.png; do
    [ -f $d/$f ] && [ ! -f $d/ancienne_optique/$f ] && cp -p $d/$f $d/ancienne_optique/$f
  done
  for dom in 1 2; do OPTIQUE=kok $PY -W ignore aod_poussiere.py $d $dom > $d/aod_d0${dom}_kok.out 2>&1; done
  $PY -W ignore analyse_fenetre.py $d $deb $fin $nom --bilan $R/synthese/bilan_fenetres_kok.csv > $d/analyse_kok.out 2>&1
  $PY -I -W ignore batterie_evaluation.py $d $nom $deb $fin > $d/batterie_kok.out 2>&1
  $PY -W ignore critere_periodes.py $d $nom $deb $fin > $d/critere8_kok.out 2>&1
  grep -E "^\| (2|3|4)_" $d/batterie.md | sed 's/|[^|]*|/|/1' | cut -c1-160
done <<LISTE
runs_v2/2020-21_propre/wrf 2020-21_propre 2021-01-06 2021-01-19
runs_v2/2020-21_poussiere/wrf 2020-21_poussiere 2021-03-18 2021-03-31
runs_v2/2021-22_propre/wrf 2021-22_propre 2021-12-19 2022-01-01
runs_v3/2020-21_poussiere/wrf 2020-21_poussiere 2021-03-18 2021-03-31
runs_maison/2020-21_propre/wrf 2020-21_propre 2021-01-06 2021-01-19
runs_maison/2020-21_poussiere/wrf 2020-21_poussiere 2021-03-18 2021-03-31
runs_maison/2021-22_propre/wrf 2021-22_propre 2021-12-19 2022-01-01
tests/2022-23_propre_A300_veg/wrf 2022-23_propre 2022-12-09 2022-12-22
LISTE
echo "=== $(date +%T) fini"
