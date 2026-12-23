"""2025-26 test read again with the midday definition of version 3 (22/12/2026), added after the test. Same emission, wind and trajectory index
(synthese/lien_2025_26.csv), same thresholds (0.25 / 0.20 / 0.20) ; only the hours of the airport reports change: 06-18 UTC (rule of 11/12/2026), 09-16 UTC (dust days of
version 3), 06-08 and 17-18 UTC alone. Rain and fog excluded, December-March, days with at least half of the hours. Known seasons: lien_ndjamena_v3.csv.
Intervals: whole weeks drawn at random (days in a row look alike). Last line: visibility alone, without the weather codes, and share of SYNOP reports.
Output: synthese/controles/saison_2025_26_midi.txt. Not in the repository: donnees/ghcnh (NOAA GHCNh)."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import spearmanr, rankdata
B = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(B / "scripts")); from ghcnh_jour import lire
rs = lambda a, b: spearmanr(a, b).statistic
def partielle(x, y, z):
    rx, ry, rz = rankdata(x), rankdata(y), rankdata(z); return np.corrcoef(rx - np.polyval(np.polyfit(rz, rx, 1), rz), ry - np.polyval(np.polyfit(rz, ry, 1), rz))[0, 1]
m = lire("CDI0000FTTJ"); H = {"06-18 UTC (rule)": range(6, 19), "09-16 UTC (midday)": range(9, 17), "06-08 and 17-18 UTC": (6, 7, 8, 17, 18)}
D = pd.read_csv(B / "synthese/lien_2025_26.csv", index_col=0, parse_dates=True)[["E1", "N", "I2"]]; D = D[D.index.month != 11]
V = pd.read_csv(B / "synthese/lien_ndjamena_v3.csv", index_col=0, parse_dates=True); V = V[V.index.month != 11]; L = ["E1 / E1 | N / I2 against the lowest visibility of the day (rank correlation, sign reversed) ; thresholds 0.25 / 0.20 / 0.20"]
for n, h in H.items():
    j = m[m.index.hour.isin(list(h))]; s = j[~j.pluie_brouillard]; v = s.vis.resample("D").min(); nb = j.vis.resample("D").count()
    p = (j.code_pous.astype(int).resample("D").max() > 0) | (v <= 5); g = pd.DataFrame({"y": -v, "p": p})[nb >= len(list(h)) / 2]
    x = D.join(g, how="inner").dropna(); r = (rs(x.E1, x.y), partielle(x.E1, x.y, x.N), rs(x.I2, x.y)); q = pd.qcut(x.E1.rank(method="first"), 3, labels=False)
    rng = np.random.default_rng(0); w_ = (x.index - x.index[0]).days // 7; G = [np.flatnonzero(w_ == k) for k in np.unique(w_)]; bs = [rs(x.E1.values[k], x.y.values[k]) for k in (np.concatenate([G[g_] for g_ in rng.integers(0, len(G), len(G))]) for _ in range(1000))]
    L.append(f"{n} : 2025-26 {len(x)} d : {r[0]:+.2f} / {r[1]:+.2f} / {r[2]:+.2f} ; 95 % interval of the first {np.percentile(bs, 2.5):+.2f} to {np.percentile(bs, 97.5):+.2f} ; days with dust or visibility <= 5 km {100 * x.p.astype(bool).mean():.0f} % ; by third of E1 " + " / ".join(f"{100 * x.p.astype(bool)[q == k].mean():.0f}" for k in range(3)) + " % ; median of the lowest visibility " + f"{-x.y.median():.1f} km ; visibility <= 5 km alone, by third " + " / ".join(f"{100 * (-x.y <= 5)[q == k].mean():.0f}" for k in range(3)) + " %")
    z = V.join(g, how="inner").dropna(subset=["E1", "N", "I2", "y"]); L.append("     known seasons : " + " ; ".join(f"{a}-{str(a + 1)[2:]} {rs(w.E1, w.y):+.2f} / {partielle(w.E1, w.y, w.N):+.2f} / {rs(w.I2, w.y):+.2f}" for a, w in z.groupby("saison")))
txt = "\n".join(L); print(txt); (B / "synthese/controles/saison_2025_26_midi.txt").write_text(txt + "\n")
