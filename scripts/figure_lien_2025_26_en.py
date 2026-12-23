"""[ENGLISH COPY, 16/12/2026] Figure of lien_2025_26.py (2025-26 season test) redrawn in English, WITHOUT recomputing:
reads synthese/lien_2025_26.csv (written by lien_2025_26.py) and synthese/lien_ndjamena_v3.csv (5 known seasons); same formulas
as lien_2025_26.py for T1–T3 and the reference seasons. Writes nothing but synthese/fig_lien_2025_26_en.png.
22/12/2026: right panel also with the reports of 09-16 UTC only (same numbers as controles/saison_2025_26_midi.py)."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import spearmanr, rankdata
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
B = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(B / "scripts")); from ghcnh_jour import jours, lire
def partielle(x, y, z):
    rx, ry, rz = rankdata(x), rankdata(y), rankdata(z)
    ex = rx - np.polyval(np.polyfit(rz, rx, 1), rz); ey = ry - np.polyval(np.polyfit(rz, ry, 1), rz); return np.corrcoef(ex, ey)[0, 1]
rs = lambda a, b: spearmanr(a, b).statistic
D = pd.read_csv(B / "synthese/lien_2025_26.csv", index_col=0, parse_dates=True)
D["pous"] = D.pous.astype(str).str.lower().isin(["true", "1", "1.0"])
T = D[D.index.month != 11]
t1, t2, t3 = rs(T.E1, T.mvis), partielle(T.E1, T.mvis, T.N), rs(T.I2, T.mvis)
q = pd.qcut(T.E1.rank(method="first"), 3, labels=["bas", "moyen", "haut"])
g = jours("CDI0000FTTJ"); g = g[g.n >= 6]; g["mvis"] = -g.vis_min
V = pd.read_csv(B / "synthese/lien_ndjamena_v3.csv", parse_dates=["t"]).set_index("t")[["E1", "N", "I2", "saison", "test"]]
R = V.join(g[["mvis", "pous"]], how="inner"); R = R[R.index.month != 11]
ref = {s: (rs(x.E1, x.mvis), partielle(x.E1, x.mvis, x.N), rs(x.I2, x.mvis)) for s in range(2020, 2025) for x in [R[R.saison == s]]}
print(f"2025-26 Dec–Mar {len(T)} days: T1 {t1:+.2f}  T2 {t2:+.2f}  T3 {t3:+.2f}"); print({s: tuple(round(v, 2) for v in r) for s, r in ref.items()})
fig, ax = plt.subplots(1, 3, figsize=(19, 4.8), gridspec_kw={"width_ratios": [2.3, 1, 1]})
a = ax[0]; a.bar(T.index, T.mvis + 10, color=np.where(T.pous, "#d4531a", "#bbbbbb"), width=0.9, label="10 − minimum visibility (km); orange = dust reported or visibility ≤ 5 km, 06–18 UTC")
a.set_ylabel("10 − minimum visibility (km)"); a2 = a.twinx(); a2.plot(T.index, T.E1 / 1e9, color="#2c5d8f", lw=1.4, label="Bodélé emission the day before (E1, Tg)")
a2.set_ylabel("Tg"); a.set_title("Season 2025-26 (never seen): computed Bodélé emission and visibility at N'Djamena")
h1, l1 = a.get_legend_handles_labels(); h2, l2 = a2.get_legend_handles_labels(); a.legend(h1 + h2, l1 + l2, fontsize=8, frameon=False, loc="upper left")
a = ax[1]; xs = np.arange(6); labs = [f"{s}-{str(s + 1)[2:]}" for s in range(2020, 2025)] + ["2025-26"]
for k, (nm, thr, col) in enumerate((("E1", 0.25, "#2c5d8f"), ("E1 given the path wind", 0.20, "#6f93bd"), ("I2", 0.20, "#d4531a"))):
    vals = [ref[s][k] for s in range(2020, 2025)] + [(t1, t2, t3)[k]]
    a.plot(xs, vals, "o-", color=col, label=f"{nm} (threshold {thr})"); a.plot(5, vals[-1], "o", ms=11, mfc="none", mec="k")
a.axhline(0.25, color="#2c5d8f", ls="--", lw=0.8); a.axhline(0.20, color="#d4531a", ls=":", lw=0.8); a.axvspan(4.5, 5.5, color="0.92")
a.set_xticks(xs, labs, rotation=30, fontsize=8); a.set(ylabel="Spearman (December–March)", title="Rules set in advance: 2025-26 and known seasons"); a.legend(fontsize=7, frameon=False)
m = lire("CDI0000FTTJ"); m = m[(m.index.hour >= 9) & (m.index.hour <= 16)]; midi = ((m.code_pous.astype(int).resample("D").max() > 0) | (m[~m.pluie_brouillard].vis.resample("D").min() <= 5)).reindex(T.index).astype(bool)
a = ax[2]
for dx, y, c_, lab in ((-0.2, T.pous, "#c4c4c4", "reports of 06–18 UTC"), (0.2, midi, "#d4531a", "reports of 09–16 UTC (midday)")):
    fr = [100 * y[q == k].mean() for k in ["bas", "moyen", "haut"]]; a.bar(np.arange(3) + dx, fr, 0.38, color=c_, label=lab); [a.text(i + dx, v + 1.5, f"{v:.0f}", ha="center", fontsize=9) for i, v in enumerate(fr)]
a.set_xticks(range(3), ["lowest third", "middle third", "highest third"]); a.legend(fontsize=8, frameon=False, loc="upper left")
a.set(ylabel="days with dust or visibility ≤ 5 km (%)", xlabel="Bodélé emission the day before", title="2025-26: dust at N'Djamena"); a.set_ylim(0, 125); a.set_yticks(range(0, 101, 20))
for a in ax: a.spines[["top"]].set_visible(False); a.grid(alpha=.2)
fig.tight_layout(); out = B / "synthese/fig_lien_2025_26_en.png"; fig.savefig(out, dpi=110, bbox_inches="tight"); print(out)
