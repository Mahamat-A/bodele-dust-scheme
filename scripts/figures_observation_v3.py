"""Figures 2, 8, 10 and 11 of the report, with version 3 of the observed range (22/12/2026). Reads only files of the repository:
synthese/fourchette_v3_jours.csv, lien_ndjamena_v3.csv, origine_poussiere_observee_v3_{925,850}.csv, poussiere_wrf_horaire.csv ; for the grey bars of
Figure 2, the superseded ranges of archive_v1/synthese/ (or synthese/). Same definitions as parts_wrf_v3.py and lien_origine_v3.py.
Output: synthese/fig_observation_v3_{fourchette,lien,origine,wrf}.png"""
import sys
from pathlib import Path
import numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from scipy.stats import spearmanr, rankdata
B = Path(__file__).resolve().parents[1]; S = B / "synthese"; OLD = B / "archive_v1/synthese" if (B / "archive_v1/synthese").exists() else S
sys.path.insert(0, str(B / "scripts")); import fourchette_observee_v3 as f3
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
GR, OR, BL, BC, K = "#9a9a9a", "#d4531a", "#1f4e79", "#8fb0d3", "#222222"; F = (0.57, 0.72, 0.86)
FEN = {"F1": ("2021-01-06", "2021-01-19", "Jan 2021, 1 dust day"), "F2": ("2021-03-18", "2021-03-31", "Mar 2021, dust storms"), "F3": ("2021-12-19", "2022-01-01", "Dec 2021, 8 dust days")}
TW = {"F1": 9.8, "F2": 6.8, "F3": 14.3}
d = pd.read_csv(S / "fourchette_v3_jours.csv", index_col=0, parse_dates=True)
o = pd.read_csv(OLD / "fourchette_v2_jours_S6.csv", index_col=0, parse_dates=True)
v1 = pd.read_csv(OLD / "part_desertique_observee_jours.csv", index_col=0, parse_dates=True); v1h = pd.read_csv(OLD / "borne_haute_observee_jours.csv", index_col=0, parse_dates=True)
r3 = lambda x: (100 * x.desert_bas.sum() / x.pm.sum(), 100 * x.desert_haut.sum() / x.pm.sum())
r2 = lambda x: (100 * x.desert_bas.sum() / x.pm.sum(), 100 * x.desert_haut.sum() / x.pm_local.sum())
r1 = lambda x, y: (100 * x.desert_large.sum() / x.pm.sum(), 100 * y.desert_haut.sum() / y.pm.sum())
M = pd.read_csv(S / "poussiere_wrf_horaire.csv", index_col=0, parse_dates=True)
a0 = f3.a0; ok = (a0.qc == 0).values | f3.conf; obs = a0.pm25[ok].clip(upper=985); obs = obs[~obs.index.duplicated()].rename("obs")
H = {n: M[M.window == n].join(obs, how="inner").dropna(subset=["obs"]) for n in FEN}
part = lambda n, col, k=1.0, b=0.0: [100 * f * (k * H[n][col + "_d1"] + b * H[n].boundaries_d1).sum() / H[n].obs.sum() for f in F]

# Figure 2: observed range, season and months ; three windows with the model
fig, ax = plt.subplots(1, 2, figsize=(13.5, 5), gridspec_kw={"width_ratios": [1.5, 1]}); a = ax[0]
for i, (lab, m) in enumerate((("Nov–Mar", None), ("Nov", 11), ("Dec", 12), ("Jan", 1), ("Feb", 2), ("Mar", 3))):
    s = lambda g: g if m is None else g[g.index.month == m]
    for k, (l, h, c, n) in enumerate(((*r1(s(v1), s(v1h)), "#d9d9d9", "PM2.5 report, v1.0.0 (error)"), (*r2(s(o)), GR, "version 1.0.1 of this report"), (*r3(s(d)), OR, "this version"))):
        a.bar(i + 0.26 * (k - 1), h - l, 0.23, bottom=l, color=c, label=n if i == 0 else None)
        if k == 2: a.text(i + 0.26, h + 1.2, f"{h:.0f}", ha="center", fontsize=8.5); a.text(i + 0.26, l - 1.2, f"{l:.0f}", ha="center", va="top", fontsize=8.5)
a.axvline(0.5, color="0.8", lw=0.8); a.set_xticks(range(6), ["Nov–Mar", "Nov", "Dec", "Jan", "Feb", "Mar"]); a.set(ylim=(0, 100), ylabel="desert share of PM2.5 (%)", title="a) Observed range, 2020-21 to 2024-25"); a.legend(frameon=False, fontsize=9, loc="upper left", ncol=3)
b = ax[1]
for i, n in enumerate(FEN):
    l, h = r3(d[FEN[n][0]:FEN[n][1]]); b.bar(i - 0.12, h - l, 0.36, bottom=l, color=OR, label="observed range" if i == 0 else None); b.text(i - 0.12, h + 1.2, f"{l:.0f}–{h:.0f}", ha="center", fontsize=8.5)
    for dx, k, bw, c, lab in ((0.2, 0, 1, BC, "model: CAMS boundaries only"), (0.34, 9.8, 1, K, "model: boundaries + our scheme, C × 9.8")):
        w = part(n, "scheme", k, bw); b.errorbar(i + dx, w[1], yerr=[[w[1] - w[0]], [w[2] - w[1]]], fmt="o", color=c, ms=5, capsize=4, label=lab if i == 0 else None)
b.set_xticks(range(3), [f"{n}\n{FEN[n][2]}" for n in FEN], fontsize=9); b.set(ylim=(0, 118), yticks=range(0, 101, 20), title="b) Three simulated windows"); b.legend(frameon=False, fontsize=8.5, loc="upper left")
fig.tight_layout(); fig.savefig(S / "fig_observation_v3_fourchette.png", dpi=130); plt.close(fig)

# Figure 11: our scheme against AFWA
fig, a = plt.subplots(figsize=(9.5, 4.8))
for i, n in enumerate(FEN):
    l, h = r3(d[FEN[n][0]:FEN[n][1]]); a.add_patch(plt.Rectangle((i - 0.38, l), 0.76, h - l, color="#dcdcdc", zorder=0, label="observed range" if i == 0 else None)); a.text(i - 0.36, h - 1, f"{l:.0f}–{h:.0f} %", fontsize=9, va="top", color="0.3")
    for dx, col, k, c, lab in ((-0.2, "afwa", 1, "#6b6b6b", "AFWA"), (0, "scheme", 1, OR, "our scheme, C from the MODIS budget"), (0.2, "scheme", TW[n], BL, "our scheme, C × twin factor of the window")):
        w = part(n, col, k); a.errorbar(i + dx, w[1], yerr=[[w[1] - w[0]], [w[2] - w[1]]], fmt="o", color=c, ms=6.5, capsize=4, lw=1.5, label=lab if i == 0 else None)
        if k != 1: a.text(i + dx, w[2] + 2.5, f"× {k}", ha="center", fontsize=9, color=c)
a.set_xticks(range(3), [f"{n}\n{FEN[n][2]}" for n in FEN]); a.set(ylabel="desert share of PM2.5 at N'Djamena (%)", ylim=(0, 140)); a.grid(axis="y", alpha=0.25); a.legend(frameon=False, fontsize=9, loc="upper left")
fig.tight_layout(); fig.savefig(S / "fig_observation_v3_wrf.png", dpi=130); plt.close(fig)

# Figure 10: origin of the air
CL = ["Bodélé", "Est", "Nord", "Sud-Ouest", "stagnant"]; EN = ["Bodélé", "East", "North", "South-west", "stagnant"]
fig, ax = plt.subplots(1, 2, figsize=(12.5, 4.5), sharey=True)
for a, lev, alt in zip(ax, (925, 850), ("about 0.5 km above ground", "about 1.2 km above ground")):
    x = pd.read_csv(S / f"origine_poussiere_observee_v3_{lev}.csv", index_col=0, parse_dates=True).dropna(subset=["bas", "haut"]); x = x[x.index.month != 11]; X = np.arange(len(CL))
    air, lo, hi = [100 * x[c].mean() for c in CL], [100 * (x[c] * x.bas).sum() / x.bas.sum() for c in CL], [100 * (x[c] * x.haut).sum() / x.haut.sum() for c in CL]
    for dx, y, c, lab in ((-0.27, air, "#cfcfcf", "share of the air"), (0, lo, OR, "share of the observed dust, lower limit"), (0.27, hi, "#f0b795", "share of the observed dust, upper limit")):
        a.bar(X + dx, y, 0.25, color=c, label=lab); [a.text(q + dx, v + 1, f"{v:.0f}", ha="center", fontsize=8.5) for q, v in zip(X, y)]
    a.set_xticks(X, EN); a.set_ylim(0, 80); a.set_title(f"{lev} hPa, {alt} ({len(x)} days, December–March)", fontsize=10.5)
ax[0].set_ylabel("%"); ax[1].legend(frameon=False, fontsize=9, loc="upper right"); fig.tight_layout(); fig.savefig(S / "fig_observation_v3_origine.png", dpi=130); plt.close(fig)

# Figure 8: link on the test days
def partielle(x, y, z):
    rx, ry, rz = rankdata(x), rankdata(y), rankdata(z); return np.corrcoef(rx - np.polyval(np.polyfit(rz, rx, 1), rz), ry - np.polyval(np.polyfit(rz, ry, 1), rz))[0, 1]
D = pd.read_csv(S / "lien_ndjamena_v3.csv", index_col=0, parse_dates=True); T = D[D.test]; j = d.reindex(T.index).poussiere.astype(bool)
g = {"dust seen at midday (this version)": T.obs_bas}; dd = f3.jours()
g["same, METAR reports only"] = f3.basse(dd, f3.indice(9, 16, True))[2].reindex(T.index); g["dust seen at any time, 06–18 UTC"] = f3.basse(dd, f3.indice(6, 18), f3.clair(6, 18, 6))[2].reindex(T.index)
fig, ax = plt.subplots(1, 3, figsize=(16, 4.6), gridspec_kw={"width_ratios": [2, 1, 1.35]}); a = ax[0]; s = T[T.saison == 2023]; L = pd.date_range(s.index.min(), s.index.max())
a.bar(s.index, s.obs_bas, color=OR, width=0.9, label="observed desert dust at N'Djamena, lower limit (µg/m³)"); a.set_ylabel("µg/m³"); a.set_ylim(0, 1.25 * s.obs_bas.max())
a2 = a.twinx(); a2.plot(L, s.E1.reindex(L) / 1e9, color=BL, lw=1.4, label="computed emission of Bodélé the day before (Tg)"); a2.set_ylabel("Tg"); a2.spines["right"].set_visible(True); a2.set_ylim(0, 1.25 * s.E1.max() / 1e9)
h1, l1 = a.get_legend_handles_labels(); h2, l2 = a2.get_legend_handles_labels(); a.legend(h1 + h2, l1 + l2, frameon=False, fontsize=8.5, loc="upper left"); a.set_title("a) One season, 2023-24 (test days only)")
b = ax[1]; q = pd.qcut(T.E1.rank(method="first"), 5, labels=False); y = [100 * j[q == k].mean() for k in range(5)]; b.bar(range(5), y, color=["#f7d3bf", "#f2b797", "#ea986d", "#e07642", OR]); [b.text(k, v + 1.5, f"{v:.0f} %", ha="center", fontsize=9) for k, v in enumerate(y)]
b.set_xticks(range(5), ["lowest\nfifth", "", "", "", "highest\nfifth"]); b.set(ylim=(0, 100), ylabel="share of days with dust in N'Djamena (%)", xlabel="computed emission of Bodélé the day before", title=f"b) Dust days ({len(T)} test days)")
c = ax[2]; R = [("emission the day before\n(threshold 0.4)", 0.4, lambda z: spearmanr(T.E1, z).statistic), ("same, for equal wind\nalong the path (0.3)", 0.3, lambda z: partielle(T.E1, z, T.N)), ("trajectory index\n(0.3)", 0.3, lambda z: spearmanr(T.I2, z).statistic)]
for k, ((n, z), col, mk) in enumerate(zip(g.items(), (OR, K, GR), ("o", "s", "D"))): c.plot([f(z) for _, _, f in R], np.arange(3) + 0.16 * (k - 1), mk, color=col, ms=7, label=n)
for i, (_, t, _) in enumerate(R): c.plot([t, t], [i - 0.36, i + 0.36], "k--", lw=1.1)
c.set_yticks(range(3), [r[0] for r in R], fontsize=9); c.set_ylim(3.3, -0.5); c.set(xlim=(0.15, 0.55), xlabel="rank correlation (dashed: threshold set in advance)", title="c) The rules, for three readings of the reports"); c.legend(frameon=False, fontsize=8.5, loc="lower left"); c.grid(axis="x", alpha=0.25)
fig.tight_layout(); fig.savefig(S / "fig_observation_v3_lien.png", dpi=130); plt.close(fig); print("ok")
