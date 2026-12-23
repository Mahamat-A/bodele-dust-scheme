"""How much does the "Bodélé / east" split of the observed dust depend on the edge of the box and on the arrival point? (22/12/2026, after the independent review of version 2.0.0)
Same winds, same scheme (Heun, 15 min, 72 h), same days and same lower limit as origine_poussiere_observee_v3.py, December-March, 925 and 850 hPa. Five arrival points:
N'Djamena, then 0.5 degree north, south, east and west. For each path: does it cross the box, how close does it pass, where does it end.
Second part: rank correlation between the emission of the day before (E1) and the observed dust, by origin of the air (days outside the ten windows and all days).
Output: synthese/controles/limite_boite_origine.txt. Not in the repository: era5/saisons_seches (ERA5)."""
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import spearmanr, rankdata
B = Path(__file__).resolve().parents[2]
src = (B / "scripts/origine_poussiere_observee_v3.py").read_text().replace("Path(__file__).resolve().parents[1]", "B0")
ns = {"B0": B}; exec(src[:src.index("def retro(")], ns); vent, R_T, DT, NPAS = ns["vent"], ns["R_T"], ns["DT"], ns["NPAS"]
J = pd.read_csv(B / "synthese/fourchette_v3_jours.csv", index_col=0, parse_dates=True); J = J[J.index.month != 11].dropna(subset=["desert_bas"])
LA0 = np.array([12.1348, 12.6348, 11.6348, 12.1348, 12.1348]); LO0 = np.array([15.0557, 15.0557, 15.0557, 15.5557, 14.5557])
def chemins(lev, t):
    la, lo = LA0.copy(), LO0.copy(); P = [(la, lo)]
    for _ in range(NPAS):
        v1 = vent(lev, t, la, lo); la1 = la - np.degrees(v1[1] * DT / R_T); lo1 = lo - np.degrees(v1[0] * DT / (R_T * np.cos(np.radians(la))))
        v2 = vent(lev, t - pd.Timedelta(seconds=DT), la1, lo1)
        la2 = la - np.degrees(0.5 * (v1[1] + v2[1]) * DT / R_T); lo2 = lo - np.degrees(0.5 * (v1[0] + v2[0]) * DT / (R_T * np.cos(np.radians(la))))
        ok = np.isfinite(la2) & np.isfinite(lo2); la, lo = np.where(ok, la2, la), np.where(ok, lo2, lo); t = t - pd.Timedelta(seconds=DT); P.append((la, lo))
    P = np.array(P); return P[:, 0], P[:, 1]
BO = {"15.5-18N 14.5-19.5E (report)": (15.5, 18, 14.5, 19.5), "same, to 20E": (15.5, 18, 14.5, 20), "same, to 20.5E": (15.5, 18, 14.5, 20.5), "same, to 21E": (15.5, 18, 14.5, 21), "16-17.8N 16.5-19E (centre of the depression)": (16, 17.8, 16.5, 19)}
dans = lambda la, lo, b: ((la >= b[0]) & (la <= b[1]) & (lo >= b[2]) & (lo <= b[3])).any(0)
L = [f"Origin of the air and edge of the Bodele box, December-March, {len(J)} days, share of the observed dust (lower limit)"]
for lev in (925, 850):
    R = {k: np.zeros((len(J), 4, 5), bool) for k in BO}; est = np.zeros((len(J), 4, 5), bool); d = np.zeros((len(J), 4, 5)); enn = np.zeros((len(J), 4, 5), bool)
    for a, j in enumerate(J.index):
        for c, h in enumerate((6, 9, 12, 15)):
            la, lo = chemins(lev, j + pd.Timedelta(hours=h))
            for k, b in BO.items(): R[k][a, c] = dans(la, lo, b)
            est[a, c] = lo[-1] >= 19; enn[a, c] = dans(la, lo, (16, 19, 21, 24)); b = BO["15.5-18N 14.5-19.5E (report)"]
            dy = np.maximum(0, np.maximum(b[0] - la, la - b[1])) * 111.2; dx = np.maximum(0, np.maximum(b[2] - lo, lo - b[3])) * 111.2 * np.cos(np.radians(la)); d[a, c] = np.hypot(dx, dy).min(0)
    w = np.repeat(np.repeat(J.desert_bas.values[:, None, None], 4, 1), 5, 2); s = lambda m, i: 100 * (w[..., i] * m[..., i]).sum() / w[..., i].sum()
    L.append(f"\n{lev} hPa ; five arrival points: N'Djamena / 0.5 degree N / S / E / W")
    for k in BO: L.append(f"   {k:46s} crosses the box " + " / ".join(f"{s(R[k], i):.0f}" for i in range(5)) + " % ; other air ending east of 19E " + " / ".join(f"{s(~R[k] & est, i):.0f}" for i in range(5)) + " %")
    e = ~R["15.5-18N 14.5-19.5E (report)"] & est; f = lambda m: 100 * (w * e * m)[..., 0].sum() / (w * e)[..., 0].sum()
    L.append(f"   of the 'east' dust of the report (arrival at N'Djamena): path within 50 km of the box {f(d < 50):.0f} %, 100 km {f(d < 100):.0f} %, 200 km {f(d < 200):.0f} % ; path crossing Ennedi (16-19N 21-24E) {f(enn):.0f} %")
rs = lambda a, b: spearmanr(a, b).statistic
def par(x, y, z):
    rx, ry, rz = rankdata(x), rankdata(y), rankdata(z); return np.corrcoef(rx - np.polyval(np.polyfit(rz, rx, 1), rz), ry - np.polyval(np.polyfit(rz, ry, 1), rz))[0, 1]
V = pd.read_csv(B / "synthese/lien_ndjamena_v3.csv", index_col=0, parse_dates=True); L.append("\nLink E1 - observed dust by origin of the air (925 hPa, December-March): rank correlation, 95 % interval (whole months), then for equal wind along the path")
O = pd.read_csv(B / "synthese/origine_poussiere_observee_v3_925.csv", index_col=0, parse_dates=True)[["Bodélé", "Est", "bas"]]
X = V[["E1", "N", "test"]].join(O, how="inner"); X = X[X.index.month != 11].dropna(); X["test"] = X.test.astype(str).str.lower().isin(["true", "1", "1.0"]); rng = np.random.default_rng(0)
for nom, x in (("test days", X[X.test]), ("all days", X)):
    for k, z in (("air over Bodele (3 or 4 paths of 4)", x[x["Bodélé"] >= .75]), ("air from the east (3 or 4 of 4)", x[x["Est"] >= .75]), ("no path over Bodele", x[x["Bodélé"] == 0])):
        mo = z.index.to_period("M"); G = [np.flatnonzero(mo == m) for m in mo.unique()]; b = [rs(z.E1.values[i], z.bas.values[i]) for i in (np.concatenate([G[g] for g in rng.integers(0, len(G), len(G))]) for _ in range(1000))]
        L.append(f"   {nom:9s} {k:36s} {len(z):3d} d : {rs(z.E1, z.bas):+.2f} ({np.nanpercentile(b, 2.5):+.2f} to {np.nanpercentile(b, 97.5):+.2f}) ; {par(z.E1, z.bas, z.N):+.2f}")
txt = "\n".join(L); print(txt); (B / "synthese/controles/limite_boite_origine.txt").write_text(txt + "\n")
