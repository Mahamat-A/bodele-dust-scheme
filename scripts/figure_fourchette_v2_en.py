"""[ENGLISH COPY, 16/12/2026: labels and output name only] Figure de la reconstruction du 15/12/2026 (après coup) : fourchette observée v1 (défaut B1) contre v2 (règle réparée) et variantes ;
critère 9 de J3 (bords + C ×9,8) par fenêtre.  ->  synthese/fig_fourchette_v2.png"""
from pathlib import Path
import numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
B = Path(__file__).resolve().parents[1]
V = {"corrected (S = 6 km)": "S6", "S = 7 km": "S7", "S = 8 km": "S8", "present weather METAR only, S = 6": "S6_wwmetar", "present weather METAR only, S = 7": "S7_wwmetar"}
D = {k: pd.read_csv(B / f"synthese/fourchette_v2_jours_{v}.csv", index_col=0, parse_dates=True) for k, v in V.items()}
v1 = pd.read_csv(B / "synthese/part_desertique_observee_jours.csv", index_col=0, parse_dates=True); v1h = pd.read_csv(B / "synthese/borne_haute_observee_jours.csv", index_col=0, parse_dates=True)
def rng(g, lo="desert_bas", pm="pm", hi="desert_haut", pmh="pm_local"):
    l = 100 * g[lo].sum() / g[pm].sum() if g[lo].notna().all() else np.nan
    return l, 100 * g[hi].sum() / g[pmh].sum()
per = [("Season", None), ("Nov", 11), ("Dec", 12), ("Jan", 1), ("Feb", 2), ("Mar", 3)]
fig, ax = plt.subplots(1, 2, figsize=(14, 5.6), gridspec_kw={"width_ratios": [1.25, 1]})
vus = set(); a = ax[0]; cols = ["#999999", "#c0392b", "#e59866", "#f5cba7", "#2471a3", "#85c1e9"]; nv = 1 + len(V); wd = 0.8 / nv
for i, (lab, mo) in enumerate(per):
    sel = (lambda g: g) if mo is None else (lambda g, mo=mo: g[g.index.month == mo])
    l, h = rng(sel(v1).join(sel(v1h).desert_haut), "desert_large", "pm", "desert_haut", "pm")
    a.bar(i - 0.4 + wd / 2, h - l, wd * 0.9, bottom=l, color=cols[0], label="v1.0.0 published (error)" if i == 0 else None)
    for k, (nm, g) in enumerate(D.items()):
        l, h = rng(sel(g)); x = i - 0.4 + wd * (k + 1.5)
        if np.isnan(l): a.plot([x, x], [0, h], color=cols[k + 1], lw=1, ls=":"); a.plot(x, h, "_", color=cols[k + 1], ms=10)
        else: a.bar(x, h - l, wd * 0.9, bottom=l, color=cols[k + 1], label=nm if nm not in vus else None); vus.add(nm)
a.set_xticks(range(len(per)), [p[0] for p in per]); a.set(ylabel="desert share of PM2.5 (%)", ylim=(0, 100),
      title="a) Observed range (lower – upper bound), dry season 2020–2025")
a.legend(fontsize=8, frameon=False, ncol=2, loc="upper left"); a.spines[["top", "right"]].set_visible(False)
a.text(0.99, 0.02, "dotted: lower bound undefined (too few clear days)", transform=a.transAxes, ha="right", fontsize=7.5, color="0.35")
b = ax[1]; FEN = {"F1": ("runs_bords/2020-21_propre/wrf", "2021-01-06", "2021-01-19"), "F2": ("runs_bords/2020-21_poussiere/wrf", "2021-03-18", "2021-03-31"),
                  "F3": ("runs_bords/2021-22_propre/wrf", "2021-12-19", "2022-01-01")}
for i, (n, (r, d0, d1)) in enumerate(FEN.items()):
    for k, (nm, key, c) in enumerate((("v1.0.0", None, cols[0]), ("corrected", "corrected (S = 6 km)", cols[1]), ("METAR present weather, S = 7", "present weather METAR only, S = 7", cols[5]))):
        if key is None: l, h = rng(v1[d0:d1].join(v1h[d0:d1].desert_haut), "desert_large", "pm", "desert_haut", "pm")
        else: l, h = rng(D[key][d0:d1])
        b.bar(i - 0.27 + 0.18 * k, h - l, 0.16, bottom=l, color=c, label=f"observed: {nm}" if i == 0 else None)
    hh = pd.read_csv(B / r / "combinaison_bords_horaire.csv", index_col=0); d = 9.8 * hh.maison + hh.bords
    w = [100 * f * d.sum() / hh.obs.sum() for f in (0.57, 0.72, 0.97)]
    b.errorbar(i + 0.3, w[1], yerr=[[w[1] - w[0]], [w[2] - w[1]]], fmt="o", color="k", capsize=5, label="WRF: CAMS boundaries + C × 9.8" if i == 0 else None)
b.set_xticks(range(3), list(FEN)); b.set(ylim=(0, 100), ylabel="desert share of PM2.5 (%)", title="b) Desert-share test (boundaries + C × 9.8):\npassed if the ranges overlap")
b.legend(fontsize=8, frameon=False, loc="upper left"); b.spines[["top", "right"]].set_visible(False)
fig.suptitle("Corrected observed range (visibility read from METAR reports only)", fontsize=11)
fig.tight_layout(); out = B / "synthese/fig_fourchette_v2_en.png"; fig.savefig(out, dpi=120); print(out)
