"""[VERSION FRANÇAISE, 16/12/2026, tracé seul, sans codes internes] Figure de lien_2025_26.py redessinée SANS recalcul :
reads synthese/lien_2025_26.csv (written by lien_2025_26.py) and synthese/lien_ndjamena_v3.csv (5 known seasons); same formulas
as lien_2025_26.py for T1–T3 and the reference seasons. N'écrit que synthese/fig_lien_2025_26_fr.png."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import spearmanr, rankdata
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
B = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(B / "scripts")); from ghcnh_jour import jours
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
a = ax[0]; a.bar(T.index, T.mvis + 10, color=np.where(T.pous, "#d4531a", "#bbbbbb"), width=0.9, label="10 − visibilité minimale (km) ; orange = jour de poussière METAR")
a.set_ylabel("10 − visibilité minimale (km)"); a2 = a.twinx(); a2.plot(T.index, T.E1 / 1e9, color="#2c5d8f", lw=1.4, label="émission de Bodélé la veille (E1, Tg)")
a2.set_ylabel("Tg"); a.set_title("Saison 2025-26 (jamais vue) : émission calculée de Bodélé et visibilité à N'Djamena")
h1, l1 = a.get_legend_handles_labels(); h2, l2 = a2.get_legend_handles_labels(); a.legend(h1 + h2, l1 + l2, fontsize=8, frameon=False, loc="upper left")
a = ax[1]; xs = np.arange(6); labs = [f"{s}-{str(s + 1)[2:]}" for s in range(2020, 2025)] + ["2025-26"]
for k, (nm, thr, col) in enumerate((("E1", 0.25, "#2c5d8f"), ("E1 sachant le vent d'axe", 0.20, "#6f93bd"), ("I2", 0.20, "#d4531a"))):
    vals = [ref[s][k] for s in range(2020, 2025)] + [(t1, t2, t3)[k]]
    a.plot(xs, vals, "o-", color=col, label=f"{nm} (seuil {thr})".replace(".", ",")); a.plot(5, vals[-1], "o", ms=11, mfc="none", mec="k")
a.axhline(0.25, color="#2c5d8f", ls="--", lw=0.8); a.axhline(0.20, color="#d4531a", ls=":", lw=0.8); a.axvspan(4.5, 5.5, color="0.92")
a.set_xticks(xs, labs, rotation=30, fontsize=8); a.set(ylabel="Spearman (décembre–mars)", title="Règles fixées d'avance : 2025-26 et saisons connues"); a.legend(fontsize=7, frameon=False)
a = ax[2]; fr = [T.pous[q == k].mean() for k in ["bas", "moyen", "haut"]]
a.bar(range(3), fr, color=["#c9d9ea", "#6f93bd", "#2c5d8f"]); a.set_xticks(range(3), ["E1 bas", "E1 moyen", "E1 haut"])
a.set(ylabel="part des jours de poussière METAR", title="2025-26 : poussière à N'Djamena\nselon l'émission de Bodélé la veille"); a.set_ylim(0, 1)
for a in ax: a.spines[["top"]].set_visible(False); a.grid(alpha=.2)
fig.tight_layout(); out = B / "synthese/fig_lien_2025_26_fr.png"; fig.savefig(out, dpi=110, bbox_inches="tight"); print(out)
