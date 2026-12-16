"""Figure V4 (14/12/2026) : forme des profils de poussière (extinction normalisée) CALIOP / WRF (C ×9,8, + bords en F3) / CAMS,
profils colocalisés -> synthese/fig_verif_calipso.png"""
from pathlib import Path
import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
B = Path(__file__).resolve().parents[1]; S = B / "synthese"
P = np.load(S / "verif_calipso_profils.npz"); Z = P["Z"]
OR, K_, GR, VI = "#c0622b", "#222222", "#9a9a9a", "#6a3d9a"
TIT = {"F1": "F1 propre (janv. 2021)", "F2": "F2 poussière (mars 2021)", "F3": "F3 propre (déc. 2021)"}
COL = [("nord (Bodélé)", "jour", "Bodélé, jour (≈ 13h30)"), ("nord (Bodélé)", "nuit", "Bodélé, nuit (≈ 01h30)"),
       ("sud (N'Djamena)", "jour", "Sud / N'Djamena, jour"), ("sud (N'Djamena)", "nuit", "Sud / N'Djamena, nuit")]
fig, ax = plt.subplots(3, 4, figsize=(15, 12), sharey=True)
for i, fn in enumerate(TIT):
    for j, (z, jn, t) in enumerate(COL):
        a = ax[i, j]
        for src, col, lw in (("CALIOP", K_, 2.6), ("WRF", OR, 2), ("CAMS", VI, 2)):
            e = P[f"{fn}|{z}|{jn}|{src}"]; s = np.trapezoid(e, Z)
            zm = np.trapezoid(e * Z, Z) / s / 1000
            a.plot(e / s * 1000, Z / 1000, color=col, lw=lw, label=f"{src} : AOD {s / 1000:.2f}, haut. moy. {zm:.2f} km")
        a.axhline(1.5, color=GR, lw=0.8, ls="--"); a.set(ylim=(0, 6), xlim=(0, None), title=f"{TIT[fn]}\n{t}")
        a.legend(frameon=False, fontsize=7, loc="upper right")
        if j == 0: a.set_ylabel("hauteur au-dessus du sol (km)")
        if i == 2: a.set_xlabel("forme du profil (km⁻¹, intégrale = 1)")
fig.suptitle("Poussière vue par le lidar CALIPSO (noir) contre WRF notre schéma C ×9,8 (orange ; + bords CAMS en F3) et CAMS (violet)", y=0.995)
fig.tight_layout(); fig.savefig(S / "fig_verif_calipso.png", dpi=110); print(S / "fig_verif_calipso.png")
