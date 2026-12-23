"""Check made during the audit of 19/12/2026. (1) contrôle Q1 (prévu AVANT le test 2025-26, jamais calculé) : GHCNh contre ISD, vis_min journalière de jour,
nov. 2020 – mars 2025 ; (2) composition des sources de la visibilité GHCNh (FM-12 SYNOP / FM-15 METAR) par saison ;
(3) T1–T3 2025-26 recalculés avec la visibilité des METAR (FM-15) seuls, mêmes E1, N, I2 (lien_2025_26.csv)."""
import sys
import numpy as np, pandas as pd
from pathlib import Path
from scipy.stats import spearmanr, rankdata
B = Path(__file__).resolve().parents[2]
STRICT = {6, 7, 8, 9, 30, 31, 32, 33, 34, 35}
def code(s):
    s = s.map(lambda x: str(x) if pd.notna(x) else "").str.split(":").str[-1]; return pd.to_numeric(s, errors="coerce")
fs = sorted((B / "donnees/ghcnh").glob("GHCNh_CDI0000FTTJ_20*.psv"))
m = pd.concat([pd.read_csv(f, sep="|", usecols=["DATE", "visibility", "visibility_Report_Type", "pres_wx_MW1", "pres_wx_MW2", "pres_wx_MW3"], dtype=str, low_memory=False) for f in fs])
m["t"] = pd.to_datetime(m.DATE); m = m.drop_duplicates("t").set_index("t").sort_index()
m["vis"] = pd.to_numeric(m.visibility, errors="coerce")
W = pd.concat([code(m[c]) for c in ("pres_wx_MW1", "pres_wx_MW2", "pres_wx_MW3")], axis=1)
m["pb"] = ((W >= 40) & (W <= 99) & ~W.isin(STRICT)).any(axis=1); m["cp"] = W.isin(STRICT).any(axis=1)
j = m[(m.index.hour >= 6) & (m.index.hour <= 18)]
saison = lambda idx: np.where(idx.month >= 11, idx.year, idx.year - 1)
jj = j[j.index.month.isin([11, 12, 1, 2, 3])]
print("(2) Part des heures de jour (nov–mars) dont la visibilité GHCNh vient d'un SYNOP (FM12) / METAR (FM15) / autre :")
print(pd.crosstab(saison(jj.index), jj.visibility_Report_Type.fillna("NA"), normalize="index").round(2))
print("    part des valeurs ≥ 10 km : FM12", round((jj.vis[jj.visibility_Report_Type == "FM12"] >= 10).mean(), 2),
      "; FM15", round((jj.vis[jj.visibility_Report_Type == "FM15"] >= 10).mean(), 2))
def journalier(sel):
    sec = sel[~sel.pb]
    d = pd.DataFrame({"n": sel.vis.resample("D").count(), "vis_min": sec.vis.resample("D").min()})
    return d
g_all = journalier(j); g_all = g_all[g_all.n >= 6]
j15 = j[j.visibility_Report_Type == "FM15"]
g15 = journalier(j15); g15 = g15[g15.n >= 6]
# (1) Q1 : ISD (même définition : jour 06–18 UTC, hors pluie/brouillard), deux lectures : comme v1 (drop_duplicates) et METAR seuls
isd = pd.concat([pd.read_csv(f, low_memory=False, usecols=lambda c: c in ("DATE", "VIS", "MW1", "MW2", "REPORT_TYPE")) for f in sorted((B / "donnees/isd/ndjamena_complet").glob("20*.csv"))])
isd["t"] = pd.to_datetime(isd.DATE); isd = isd.set_index("t").sort_index()
isd["vis"] = pd.to_numeric(isd.VIS.astype(str).str.split(",").str[0], errors="coerce") / 1000; isd.loc[isd.vis >= 999, "vis"] = np.nan
ww = lambda s: pd.to_numeric(s.astype(str).str.split(",").str[0], errors="coerce")
isd["w1"], isd["w2"] = ww(isd.MW1), ww(isd.MW2)
isd["pb"] = ((isd.w1.between(40, 99) & ~isd.w1.isin(STRICT)) | (isd.w2.between(40, 99) & ~isd.w2.isin(STRICT)))
ij = isd[(isd.index.hour >= 6) & (isd.index.hour <= 18)]
def jisd(sel):
    sec = sel[~sel.pb]; d = pd.DataFrame({"n": sel.vis.resample("D").count(), "vis_min": sec.vis.resample("D").min()}); return d[d.n >= 6]
variants = {"ISD comme v1 (drop_duplicates)": jisd(ij[~ij.index.duplicated()]), "ISD METAR seuls (FM-15)": jisd(ij[ij.REPORT_TYPE == "FM-15"])}
per = lambda d: d[(d.index >= "2020-11-01") & (d.index <= "2025-03-31") & d.index.month.isin([11, 12, 1, 2, 3])]
print("\n(1) Q1 (règle : corrélation vis_min journalière > 0,9 et même classement « vis ≤ 5 km » ≥ 90 %) :")
for gn, g in (("GHCNh tel que lu (ghcnh_jour)", g_all), ("GHCNh METAR seuls", g15)):
    for vn, v in variants.items():
        x = per(g).join(per(v), lsuffix="_g", rsuffix="_i", how="inner").dropna()
        r = np.corrcoef(x.vis_min_g, x.vis_min_i)[0, 1]; acc = ((x.vis_min_g <= 5) == (x.vis_min_i <= 5)).mean()
        print(f"   {gn:30s} vs {vn:32s} : {len(x)} j ; r = {r:.3f} ; accord ≤ 5 km {100 * acc:.1f} % → {'OK' if (r > 0.9 and acc >= 0.9) else 'ÉCHEC'}")
# (3) T1–T3 2025-26 avec METAR seuls
L = pd.read_csv(B / "synthese/lien_2025_26.csv", index_col=0, parse_dates=True)
def partielle(x, y, z):
    rx, ry, rz = rankdata(x), rankdata(y), rankdata(z)
    ex = rx - np.polyval(np.polyfit(rz, rx, 1), rz); ey = ry - np.polyval(np.polyfit(rz, ry, 1), rz); return np.corrcoef(ex, ey)[0, 1]
print("\n(3) Test 2025-26 (déc.–mars), T1 / T2 / T3 :")
for nom, g in (("publié (GHCNh tel que lu)", g_all), ("METAR (FM15) seuls", g15)):
    x = L[["E1", "N", "I2"]].join(g.vis_min.rename("vm"), how="inner").dropna(); x = x[x.index.month != 11]
    print(f"   {nom:28s} {len(x)} j : T1 {spearmanr(x.E1, -x.vm).statistic:+.2f} ; T2 {partielle(x.E1, -x.vm, x.N):+.2f} ; T3 {spearmanr(x.I2, -x.vm).statistic:+.2f}")
x = L.join(g_all.vis_min.rename("vm"), how="inner"); print("   contrôle : vis_min relu = vis_min de lien_2025_26.csv :", np.allclose(x.vm, x.vis_min, equal_nan=True))
# part FM12 en 2025-26 déc–mars, et vis_min différente
y = g_all.join(g15, lsuffix="_tous", rsuffix="_metar", how="inner"); y = y[(y.index >= "2025-12-01") & (y.index <= "2026-03-31")]
print(f"   2025-26 déc–mars : vis_min (tous) ≠ vis_min (METAR) sur {(y.vis_min_tous != y.vis_min_metar).mean() * 100:.0f} % des jours ; "
      f"médianes {y.vis_min_tous.median()} / {y.vis_min_metar.median()} km")
