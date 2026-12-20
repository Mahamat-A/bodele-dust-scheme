"""[ENGLISH COPY, 16/12/2026: labels and output name only] Figures du rapport « schéma maison » refaites avec la fourchette observée v2 (15/12/2026) ; les anciennes figures sont gardées.
  - fig_verdict_etape7_v2.png : étape 7, critère 9 (mêmes valeurs WRF que figure_verdict_etape7.py ; seule la fourchette observée change) ;
  - fig_origine_v2.png        : part de la poussière observée par origine de l'air (classes de origine_poussiere_observee_{925,850}.csv) ;
  - fig_lien_test_v2.png      : lien Bodélé → N'Djamena sur les jours de test (E1, N, I2 de lien_ndjamena_v2.csv).
Fourchette v2 principale : fourchette_v2_jours_S6.csv."""
from pathlib import Path
import numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from scipy.stats import spearmanr, rankdata
B = Path(__file__).resolve().parents[1]; S = B / "synthese"
g6 = pd.read_csv(S / "fourchette_v2_jours_S6.csv", index_col=0, parse_dates=True)
def rng(a, b): x = g6[a:b]; return 100 * x.desert_bas.sum() / x.pm.sum(), 100 * x.desert_haut.sum() / x.pm_local.sum()

# 1) étape 7
F = ["F1 clean\nJan 2021", "F2 dusty\nMar 2021", "F3 clean\nDec 2021"]
obs = [rng("2021-01-06", "2021-01-19"), rng("2021-03-18", "2021-03-31"), rng("2021-12-19", "2022-01-01")]
# 19/12/2026 : F2 recalculé sur les mêmes heures que la fourchette (heures de tempête comprises ; synthese/parts_wrf_memes_heures.txt)
v2 = [(37, 46, 62), (36.5, 46.1, 62.2), (75, 94, 127)]; ma = [(0.82, 1.04, 1.40), (1.9, 2.4, 3.2), (2.85, 3.59, 4.84)]; R = [9.8, 6.8, 14.3]
fig, ax = plt.subplots(figsize=(9.5, 5))
for i in range(3):
    ax.add_patch(plt.Rectangle((i - 0.38, obs[i][0]), 0.76, obs[i][1] - obs[i][0], color="#cfcfcf", zorder=0, label="observed range (corrected)" if i == 0 else None))
    for dx, (lo, c, hi), col, lab in ((-0.22, v2[i], "#7a7a7a", "AFWA"), (0.0, ma[i], "#d4531a", "our scheme, C from the MODIS budget"),
                                      (0.22, tuple(v * R[i] for v in ma[i]), "#1f4e79", "our scheme, C × twin factor of the window")):
        ax.errorbar(i + dx, c, yerr=[[c - lo], [hi - c]], fmt="o", color=col, ms=7, capsize=4, lw=1.6, label=lab if i == 0 else None)
    ax.text(i + 0.22, ma[i][2] * R[i] + 3, f"×{R[i]}", ha="center", fontsize=9, color="#1f4e79")
ax.set_xticks(range(3), F); ax.set_ylabel("desert share of PM2.5 at N'Djamena (%)"); ax.set_ylim(0, 135)
ax.grid(axis="y", alpha=0.3); ax.legend(fontsize=8.5, loc="upper left"); ax.set_title("Desert share at N'Djamena in WRF-Chem: low / central / high", fontsize=11)
fig.tight_layout(); fig.savefig(S / "fig_verdict_etape7_v2_en.png", dpi=130); plt.close(fig)

# 2) origine
CL = ["Bodélé", "Est", "Nord", "Sud-Ouest"]; EN = {"Bodélé": "Bodélé", "Est": "East", "Nord": "North", "Sud-Ouest": "South-west"}; COL = {"Bodélé": "#1f4e79", "Est": "#d4531a", "Nord": "#e0a030", "Sud-Ouest": "#4f9a6a"}
fig, ax = plt.subplots(1, 2, figsize=(13, 4.8))
for k, lev in enumerate((925, 850)):
    o = pd.read_csv(S / f"origine_poussiere_observee_{lev}.csv", index_col=0, parse_dates=True); o = o[o.index.month.isin([12, 1, 2, 3])]
    x = o.join(g6[["desert_bas", "desert_haut"]], how="inner").dropna(subset=["desert_bas"])
    air = [100 * x[c].mean() for c in CL]; bas = [100 * (x[c] * x.desert_bas).sum() / x.desert_bas.sum() for c in CL]
    hau = [100 * (x[c] * x.desert_haut).sum() / x.desert_haut.sum() for c in CL]
    a = ax[k]; xx = np.arange(len(CL))
    a.bar(xx - 0.2, air, 0.38, color="#c8c8c8", label="share of air (released parcels)")
    a.bar(xx + 0.2, bas, 0.38, color=[COL[c] for c in CL], label="share of observed dust (lower bound)")
    a.plot(xx + 0.2, hau, "D", color="k", ms=6, label="share of observed dust (upper bound)")
    for i in range(len(CL)): a.text(xx[i] + 0.2, max(bas[i], hau[i]) + 2.5, f"{bas[i]:.0f} %", ha="center", fontsize=9)
    a.set_xticks(xx, [EN[c] for c in CL]); a.set_ylim(0, 80); a.set_ylabel("%"); a.set_title(f"{lev} hPa — December–March, {len(x)} days")
    a.spines[["top", "right"]].set_visible(False)
    if k == 0: a.legend(fontsize=8, frameon=False, loc="upper right")
fig.suptitle("Where does the air of N'Djamena dust days come from? (72 h ERA5 back-trajectories; observed dust)", fontsize=11)
fig.tight_layout(); fig.savefig(S / "fig_origine_v2_en.png", dpi=130); plt.close(fig)

# 3) lien sur les jours de test
lien = pd.read_csv(S / "lien_ndjamena_v2.csv", index_col=0, parse_dates=True).drop(columns=["obs_bas", "obs_haut"])
D = lien.join(g6[["desert_bas"]], how="inner").rename(columns={"desert_bas": "obs"}); T = D[D.test].dropna(subset=["obs", "E1", "N"])
def partielle(x, y, z):
    rx, ry, rz = rankdata(x), rankdata(y), rankdata(z)
    ex = rx - np.polyval(np.polyfit(rz, rx, 1), rz); ey = ry - np.polyval(np.polyfit(rz, ry, 1), rz); return np.corrcoef(ex, ey)[0, 1]
fig, ax = plt.subplots(1, 3, figsize=(17, 4.8), gridspec_kw={"width_ratios": [2.1, 1, 1]})
a = ax[0]; s0 = T[T.saison == 2023]
a.bar(s0.index, s0.obs, color="#bbbbbb", width=0.9, label="observed desert dust at N'Djamena (lower bound, µg/m³)")
e1j = s0.E1.reindex(pd.date_range(s0.index.min(), s0.index.max()))   # NaN hors jours de test : pas de trait à travers les trous
a2 = a.twinx(); a2.plot(e1j.index, e1j / 1e9, "-", color="#1f4e79", lw=1.3, label="Bodélé emission the day before (E1, Tg)")
a.set(ylabel="µg/m³", title="Season 2023-24 (test days): Bodélé emission and dust at N'Djamena"); a2.set_ylabel("Tg")
h1, l1 = a.get_legend_handles_labels(); h2, l2 = a2.get_legend_handles_labels(); a.legend(h1 + h2, l1 + l2, fontsize=8, frameon=False, loc="upper left")
b = ax[1]; q = pd.qcut(T.E1.rank(method="first"), 5, labels=False)
b.boxplot([T.obs[q == k] for k in range(5)], tick_labels=[f"Q{k + 1}" for k in range(5)], widths=0.5, showfliers=False)
b.set(xlabel="Bodélé emission the day before (quintiles, Q1 = lowest)", ylabel="observed dust (µg/m³, lower bound)", title="Test days")
b.spines[["top", "right"]].set_visible(False)
c = ax[2]; vals = [spearmanr(T.E1, T.obs).statistic, partielle(T.E1, T.obs, T.N), spearmanr(T.I2, T.obs).statistic, spearmanr(T.N, T.obs).statistic]
nm = ["E1 (Bodélé, day before)", "E1 given the path wind", "I2 (trajectories)", "path wind alone (N)"]
c.barh(range(4), vals, color=["#1f4e79", "#6f93bd", "#d4531a", "#7a7a7a"]); c.set_yticks(range(4), nm)
for x_, y_ in ((0.4, 0), (0.3, 1), (0.3, 2)): c.plot([x_, x_], [y_ - 0.4, y_ + 0.4], "k--", lw=1)
for i, v in enumerate(vals): c.text(v + 0.01, i, f"{v:+.2f}", va="center", fontsize=9)
c.axvline(0, color="k", lw=0.8); c.set(xlim=(-0.05, 0.55), xlabel="Spearman (dashes: threshold set in advance)", title=f"Rules written in advance ({len(T)} days)")
c.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig(S / "fig_lien_test_v2_en.png", dpi=120); plt.close(fig)
print("E1", round(vals[0], 3), "partielle", round(vals[1], 3), "I2", round(vals[2], 3), "N", round(vals[3], 3), len(T)); print("obs étape 7 v2", [tuple(round(v) for v in o) for o in obs])
