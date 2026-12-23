"""Check made during the audit of 19/12/2026. rapports max / Djourab des cartes A, B, AB (cases de 1°, boîte Djourab de carte_sources_seuils.py),
et part de l'émission « 83 % / 2 % » : chevauchement des boîtes complexe (15,5–18 N ; 14,5–19,5 E) et Djourab (17,8–20 N ; 17–21 E)."""
import numpy as np
from pathlib import Path
S = Path(__file__).resolve().parents[2] / "synthese"
clat = 10.5 + np.arange(13); clon = 3.5 + np.arange(23); CLA, CLO = np.meshgrid(clat, clon, indexing="ij")
dj = (CLA >= 17.8) & (CLA <= 20) & (CLO >= 17) & (CLO <= 21)
for n in ("_A5fen", "_B", "_AB"):
    f = np.load(S / f"carte_sources_1deg{n}.npy")
    print(f"carte {n:6s}: max {np.nanmax(f):.2f} ; Djourab moyenne {np.nanmean(f[dj]):.3f} → max/Djourab = {np.nanmax(f) / np.nanmean(f[dj]):.0f} ; "
          f"cases Djourab non nulles {int((np.nan_to_num(f[dj]) > 0).sum())}/{dj.sum()}")
# chevauchement des boîtes sur la grille ERA5 0,25°
elat, elon = np.linspace(28, 0, 113), np.linspace(0, 32, 129); ELA, ELO = np.meshgrid(elat, elon, indexing="ij")
bx = lambda b: (ELA >= b[0]) & (ELA <= b[1]) & (ELO >= b[2]) & (ELO <= b[3])
cx, djx = bx((15.5, 18.0, 14.5, 19.5)), bx((17.8, 20.0, 17.0, 21.0))
print("points ERA5 communs aux deux boîtes :", int((cx & djx).sum()), "(lat", sorted(set(ELA[cx & djx])), ")")
