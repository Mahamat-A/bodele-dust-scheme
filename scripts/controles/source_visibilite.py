"""Check made during the audit of 19/12/2026. sensibilité de T1 (Spearman E1 / −vis_min) à la SOURCE de la visibilité, sur les 5 saisons connues (déc.–mars),
là où ISD contient SYNOP et METAR : METAR seuls (FM-15), SYNOP seuls (FM-12), GHCNh tel que lu par le test 2025-26."""
import sys, numpy as np, pandas as pd
from pathlib import Path
from scipy.stats import spearmanr
B = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(B / "scripts"))
from ghcnh_jour import jours
STRICT = {6, 7, 8, 9, 30, 31, 32, 33, 34, 35}
isd = pd.concat([pd.read_csv(f, low_memory=False, usecols=lambda c: c in ("DATE", "VIS", "MW1", "MW2", "REPORT_TYPE")) for f in sorted((B / "donnees/isd/ndjamena_complet").glob("20*.csv"))])
isd["t"] = pd.to_datetime(isd.DATE); isd = isd.set_index("t").sort_index()
isd["vis"] = pd.to_numeric(isd.VIS.astype(str).str.split(",").str[0], errors="coerce") / 1000; isd.loc[isd.vis >= 999, "vis"] = np.nan
ww = lambda s: pd.to_numeric(s.astype(str).str.split(",").str[0], errors="coerce")
w1, w2 = ww(isd.MW1), ww(isd.MW2); isd["pb"] = (w1.between(40, 99) & ~w1.isin(STRICT)) | (w2.between(40, 99) & ~w2.isin(STRICT))
ij = isd[(isd.index.hour >= 6) & (isd.index.hour <= 18)]
def jj(sel, nmin=6):
    sec = sel[~sel.pb]; d = pd.DataFrame({"n": sel.vis.resample("D").count(), "vm": sec.vis.resample("D").min()}); return d[d.n >= nmin].vm
V = {"ISD METAR seuls": jj(ij[ij.REPORT_TYPE == "FM-15"]), "ISD SYNOP seuls": jj(ij[ij.REPORT_TYPE == "FM-12"], 4),
     "GHCNh tel que lu": jours("CDI0000FTTJ").query("n >= 6").vis_min}
L = pd.read_csv(B / "synthese/lien_ndjamena_v3.csv", index_col=0, parse_dates=True)
L = L[L.index.month != 11]
print("T1 = Spearman(E1, −vis_min), déc.–mars, jours de lien_ndjamena_v3.csv")
for s in list(range(2020, 2025)) + ["tout"]:
    x = L if s == "tout" else L[L.saison == s]
    out = []
    for n, v in V.items():
        y = x.join(v.rename("vm"), how="inner").dropna(subset=["vm"])
        out.append(f"{n} {spearmanr(y.E1, -y.vm).statistic:+.2f} ({len(y)} j)")
    print(f"  {s}: " + " ; ".join(out))
