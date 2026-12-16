"""[ENGLISH COPY, 16/12/2026: labels and output name only] Figure du diagnostic « la nuit » (14/12/2026) : devenir de la poussière de la boîte Bodélé (d02), jour (06→18 UTC) et nuit (18→06 UTC)
-> synthese/fig_bilan_nuit.png"""
from pathlib import Path
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
B = Path(__file__).resolve().parents[1]; S = B / "synthese"
d = pd.read_csv(S / "bilan_nuit.csv"); EN = {"jour": "day", "nuit": "night"}
C = {"out to the west": "#c0622b", "out to the south": "#e0a070", "deposited (budget)": "#1f5fa8", "stays in the box": "#9a9a9a"}
fig, ax = plt.subplots(1, 2, figsize=(13, 5.2), gridspec_kw={"width_ratios": [1.4, 1]})
lab, vals, att = [], [], []
for fn in ("F1", "F2", "F3"):
    for per in ("jour", "nuit"):
        q = d[(d.fen == fn) & (d.periode == per) & (d.classe > 0)]; z = d[(d.fen == fn) & (d.periode == per) & (d.classe == 0)]
        ent = -(q.F_est.sum() + q.F_nord.sum())                                   # entrée nette par l'est et le nord
        tot = q.M0.sum() + z.E_total.sum() + ent; R = q.M0.sum() + z.E_total.sum() - q.M1.sum() - q.F.sum()
        vals.append([q.F_ouest.sum() / tot, q.F_sud.sum() / tot, R / tot, q.M1.sum() / tot])
        att.append((q.sed_attendu.sum() + q.sec_attendu.sum()) / tot)
        lab.append(f"{fn} {EN[per]}\nin: {tot / 1e3:.0f} kt\n{100 * ent / tot:.0f} % via east")
v = 100 * np.array(vals); a = ax[0]; x = np.arange(len(lab)); left = np.zeros(len(lab))
for k, (nm, col) in enumerate(C.items()):
    pos = np.clip(v[:, k], 0, None); a.bar(x, pos, 0.6, bottom=left, color=col, label=nm); left += pos
for i in range(len(x)):
    a.text(x[i], 101, f"expected deposit\n{100 * att[i]:.0f} %", ha="center", fontsize=7)
a.set_xticks(x, lab, fontsize=8); a.set(ylabel="% of the dust that entered the box", ylim=(0, 125),
       title="a) Fate of the dust in the Bodélé box (WRF, d02, C as calibrated)")
a.legend(frameon=False, fontsize=7.5, loc="upper center", ncol=4, bbox_to_anchor=(0.5, -0.2))
a = ax[1]; z = d[d.classe == 0]
for k, (per, col) in enumerate((("nuit", "#1f5fa8"), ("jour", "#c0622b"))):
    q = z[z.periode == per].groupby("fen")[["bas_200m_debut", "bas_200m_milieu", "bas_200m_fin"]].mean() * 100
    for i, fn in enumerate(q.index):
        a.plot([0, 1, 2], q.loc[fn].values, "o-", color=col, alpha=0.5 + 0.25 * i, label=f"{fn} {EN[per]}")
a.set_xticks([0, 1, 2], ["start", "middle", "end"]); a.set(ylabel="% of the box mass below 200 m", ylim=(0, 60),
       title="b) Share of the dust near the ground (< 200 m)")
a.legend(frameon=False, fontsize=7.5, ncol=2)
fig.tight_layout(); fig.savefig(S / "fig_bilan_nuit_en.png", dpi=120); print(S / "fig_bilan_nuit_en.png")
