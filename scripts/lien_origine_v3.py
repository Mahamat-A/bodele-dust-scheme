"""Link Bodélé -> N'Djamena and origin of the air, recomputed with version 3 of the observed range (22/12/2026).
Only the observation changes. The computed emission of the day before (E1), the wind along the path (N) and the trajectory index (I2) come from
synthese/lien_ndjamena_v3.csv, and the origin classes of the back-trajectories from synthese/origine_poussiere_observee_v3_{925,850}.csv: none of them uses PM2.5.
Rules of 10/12/2026 (test days = days outside the ten windows): Spearman(E1, observed dust, lower limit) > 0.4 ; partial E1 | N > 0.3 ; Spearman(I2, ...) > 0.3.
Observed dust, lower limit = desert_bas of synthese/fourchette_v3_jours.csv: 0 on every day without dust at midday.
Version 2 of the observation (dust seen at any time from 06 to 18 UTC, clock of version 1.0.1) is given for comparison.
Output: synthese/lien_origine_v3.txt"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import spearmanr, rankdata
B = Path(__file__).resolve().parents[1]; S = B / "synthese"; sys.path.insert(0, str(B / "scripts")); import fourchette_observee_v3 as f3
rs = lambda a, b: spearmanr(a, b).statistic
def partielle(x, y, z):
    rx, ry, rz = rankdata(x), rankdata(y), rankdata(z); ex = rx - np.polyval(np.polyfit(rz, rx, 1), rz); ey = ry - np.polyval(np.polyfit(rz, ry, 1), rz); return np.corrcoef(ex, ey)[0, 1]
def auc(x, y): r = rankdata(x); n1 = y.sum(); n0 = len(y) - n1; return (r[y.values].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)
V3 = pd.read_csv(S / "fourchette_v3_jours.csv", index_col=0, parse_dates=True); lien = pd.read_csv(S / "lien_ndjamena_v3.csv", index_col=0, parse_dates=True).drop(columns=["obs_bas", "obs_haut"])
d = f3.jours(); toute, cl6, midi = f3.indice(6, 18), f3.clair(6, 18, 6), f3.indice(9, 16)
VAR = {"version 3 (dust at midday)": (V3.desert_bas, V3.desert_haut), "same, METAR reports only": (f3.basse(d, f3.indice(9, 16, True))[2], f3.haute(d, f3.clair(6, 18, 6, True))[2]),
       "dust at any time 06-18 UTC, version 3 clock": (f3.basse(d, toute, cl6)[2], V3.desert_haut), "PM2.5 itself, no separation": (d.pm, d.pm)}
j = f3.jours(False); VAR["version 3, flagged storm hours left out"] = (f3.basse(j, midi)[2], f3.haute(j, cl6)[2])
v2 = S / "fourchette_v2_jours_S6.csv"; v2 = v2 if v2.exists() else B / "archive_v1/synthese/fourchette_v2_jours_S6.csv"
g = pd.read_csv(v2, index_col=0, parse_dates=True); VAR["version 1.0.1 of the report (for comparison)"] = (g.desert_bas, g.desert_haut)
L = ["Results that depend on the observed dust in N'Djamena, version 3 (22/12/2026)", "", "1) Link: Bodele emission of the day before (E1) and observed dust ; test days = outside the ten windows ; rules: E1 > 0.4, E1 | N > 0.3, I2 > 0.3"]
for nom, (lo, hi) in VAR.items():
    D = lien.join(pd.DataFrame({"lo": lo, "hi": hi}), how="inner").dropna(subset=["lo", "hi", "E1", "N"])
    for lab, T in (("test", D[D.test]), ("windows", D[~D.test])):
        a, p, i = rs(T.E1, T.lo), partielle(T.E1, T.lo, T.N), rs(T.I2, T.lo)
        L.append(f"  {nom:<46s} {lab:8s} {len(T)} d : E1 {a:+.3f} ; E1 | N {p:+.3f} ; I2 {i:+.3f} ; N alone {rs(T.N, T.lo):+.3f} ; with the upper limit: E1 {rs(T.E1, T.hi):+.3f}, I2 {rs(T.I2, T.hi):+.3f}"
                 + (f" ; rules {'met' if a > .4 else 'NOT met'} / {'met' if p > .3 else 'NOT met'} / {'met' if i > .3 else 'NOT met'}" if lab == "test" else ""))
D = lien.join(V3, how="inner"); T = D[D.test]
L.append(f"  version 3, test days: {int((T.desert_bas == 0).sum())} of {len(T)} days have no observed dust (lower limit 0) ; dust days {int(T.poussiere.sum())}")
L.append("  by season, E1 : " + " ; ".join(f"{s}-{str(s + 1)[2:]} {rs(x.E1, x.desert_bas):+.2f} ({len(x)} d)" for s, x in T.groupby("saison")))
rng = np.random.default_rng(0); idx = [np.flatnonzero((T.index.to_period("M") == m)) for m in T.index.to_period("M").unique()]; e, o = T.E1.values, T.desert_bas.values; i2 = T.I2.values; bs = []
for _ in range(2000): k = np.concatenate([idx[q] for q in rng.integers(0, len(idx), len(idx))]); bs.append((rs(e[k], o[k]), rs(i2[k], o[k])))
bs = np.array(bs); L.append(f"  95 % interval, whole months drawn at random : E1 {np.percentile(bs[:, 0], 2.5):+.2f} to {np.percentile(bs[:, 0], 97.5):+.2f} ; I2 {np.percentile(bs[:, 1], 2.5):+.2f} to {np.percentile(bs[:, 1], 97.5):+.2f}")
q = pd.qcut(T.E1.rank(method="first"), 5, labels=False)
L.append("  by fifth of E1 (lowest to highest) : mean observed dust " + " / ".join(f"{T.desert_bas[q == k].mean():.0f}" for k in range(5)) + " ug/m3 ; share of dust days " + " / ".join(f"{100 * T.poussiere[q == k].mean():.0f}" for k in range(5)) + f" % ; dust day or not, area under the ROC curve {auc(T.E1, T.poussiere.astype(bool)):.2f}")
n = T[T.index.month == 11]; r = T[T.index.month != 11]
L.append(f"  November alone : E1 {rs(n.E1, n.desert_bas):+.2f} ({len(n)} d, {int(n.poussiere.sum())} dust) ; December-March {rs(r.E1, r.desert_bas):+.2f} ({len(r)} d) ; mean observed dust, all days : November {D.desert_bas[D.index.month == 11].mean():.0f}, December-March {D.desert_bas[D.index.month != 11].mean():.0f} ug/m3")
L += ["", "2) Origin of the air (72 h back-trajectories, December-March): share of the observed dust (lower / upper limit) and share of the air"]
CL = {"Bodélé": "Bodele", "Est": "East", "Nord": "North", "Sud-Ouest": "South-west", "stagnant": "stagnant"}
for lev in (925, 850):
    o_ = pd.read_csv(S / f"origine_poussiere_observee_v3_{lev}.csv", index_col=0, parse_dates=True).drop(columns=["bas", "haut", "n"])
    for nom in list(VAR)[:3] + list(VAR)[4:]:
        lo, hi = VAR[nom]; x = o_.join(pd.DataFrame({"lo": lo, "hi": hi}), how="inner").dropna(subset=["lo", "hi"]); x = x[x.index.month != 11]
        L.append(f"  {lev} hPa, {nom:<46s} {len(x)} d : " + " ; ".join(f"{e_} {100 * (x[c] * x.lo).sum() / x.lo.sum():.0f} / {100 * (x[c] * x.hi).sum() / x.hi.sum():.0f} % (air {100 * x[c].mean():.0f} %)" for c, e_ in CL.items()))
    x = o_.join(V3, how="inner"); x = x[x.index.month != 11]
    for c in ("Bodélé", "Est"):
        k = x[x[c] >= 0.75]; L.append(f"     {lev} hPa, days with at least 3 of 4 trajectories from {CL[c]} : {len(k)} ; mean observed dust {k.desert_bas.mean():.0f}-{k.desert_haut.mean():.0f} ug/m3 ; share of dust days {100 * k.poussiere.mean():.0f} %")
    k = x[x["Bodélé"] >= 0.75]; L.append(f"     {lev} hPa, Bodele days : E1 > 0 {k.desert_bas[k.E1 > 0].mean():.0f} ug/m3 ({int((k.E1 > 0).sum())} d), E1 = 0 {k.desert_bas[k.E1 == 0].mean():.0f} ug/m3 ({int((k.E1 == 0).sum())} d)")
    rng = np.random.default_rng(0); bl = [y for _, y in x.groupby(x.index.to_period("M"))]; R = []
    for _ in range(2000): z = pd.concat([bl[i] for i in rng.integers(0, len(bl), len(bl))]); R.append([100 * (z[c] * z.desert_bas).sum() / z.desert_bas.sum() for c in ("Bodélé", "Est")])
    R = np.array(R); L.append(f"     {lev} hPa, 95 % interval (whole months drawn at random) : Bodele {np.percentile(R[:, 0], 2.5):.0f}-{np.percentile(R[:, 0], 97.5):.0f} %, East {np.percentile(R[:, 1], 2.5):.0f}-{np.percentile(R[:, 1], 97.5):.0f} %")
txt = "\n".join(L); print(txt); (S / "lien_origine_v3.txt").write_text(txt + "\n")
