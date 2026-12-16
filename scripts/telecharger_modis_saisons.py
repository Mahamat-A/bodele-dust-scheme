"""Télécharge les images GIBS MODIS Deep Blue (Terra, Aqua), décembre–mars 2020-21 → 2024-25 (12/12/2026), via modis_gibs.telecharger."""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent)); import modis_gibs as mg
jours = [d for a in range(2020, 2025) for d in pd.date_range(f"{a}-12-01", f"{a + 1}-03-31")]
taches = [(f"{d:%Y-%m-%d}", s) for d in jours for s in ("Terra", "Aqua")]
with ThreadPoolExecutor(6) as ex:
    res = list(ex.map(lambda t: mg.telecharger(*t), taches))
ok = sum(r is not None for r in res)
print(f"{ok} images sur {len(taches)} ; manquantes : {[t for t, r in zip(taches, res) if r is None][:20]}")
