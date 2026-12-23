"""Why does the mass budget underestimate the emission in the twin test? (22/12/2026, reading of version 2.0.0)
Same box and same WRF output as jumeau_bilan.py (d01, every 3 h). For each window: true emission, exact outflow (dust x wind, layer by layer, five size bins),
outflow with the method of Section 4 (true column mass x mean wind at 925, 850 and 700 hPa, read in jumeau_bilan.csv), expected deposition (settling + dry deposition).
Output: synthese/controles/jumeau_decomposition.txt. Not in the repository: the WRF output (folder given by the environment variable RACINE_WRF)."""
import glob, os
from pathlib import Path
import numpy as np, pandas as pd, netCDF4
B = Path(__file__).resolve().parents[2]; RW = Path(os.environ.get("RACINE_WRF", B))
src = (B / "scripts/bilan_nuit.py").read_text().replace("Path(__file__).resolve().parents[1]", "B0")
ns = {"B0": B}; exec(src[:src.index("rows = []")], ns); etat, FEN = ns["etat"], ns["FEN"]
BOX = (15.5, 18.0, 14.5, 19.5)
L = ["Twin test: where does the underestimate come from? Box 15.5-18 N, 14.5-19.5 E, d01, every 3 h (kt over the window)"]
for fn, (nom, deb, fin) in FEN.items():
    J = pd.read_csv(B / f"runs_maison/{nom}/wrf/jumeau_bilan.csv", index_col=0, parse_dates=True); R = {}
    for f in sorted(glob.glob(str(RW / f"runs_maison/{nom}/wrf/wrfout_d01_*"))):
        with netCDF4.Dataset(f) as d:
            la, lo = np.asarray(d["XLAT"][0])[:, 0], np.asarray(d["XLONG"][0])[0]
            j = np.where((la >= BOX[0]) & (la <= BOX[1]))[0]; i = np.where((lo >= BOX[2]) & (lo <= BOX[3]))[0]; sl = (j[0], j[-1] + 1, i[0], i[-1] + 1)
            for k, x in enumerate(np.asarray(d["Times"][:])):
                t = pd.to_datetime("".join(x.astype(str)), format="%Y-%m-%d_%H:%M:%S")
                if t in J.index:
                    M, fl, ds, dd, *_ = etat(d, k, sl); R[t] = dict(M=M.sum(), F=sum(v.sum() for v in fl.values()), dep=ds.sum() + dd.sum())
    D = J.join(pd.DataFrame(R).T, how="inner"); D["vrai"] /= 1e3; D["F_masse"] /= 1e3      # t/s
    kt = lambda s: s.sum() * 3 * 3600 / 1e3; h = D.index.hour; sat = np.isin(h, (9, 12)); E = kt(D.vrai)
    pente = lambda y: float((D.vrai[sat & (D.E > 0)] * y[sat & (D.E > 0)]).sum() / (D.vrai[sat & (D.E > 0)] ** 2).sum())
    L += [f"\n{fn} ({len(D)} times) : emission {E:.0f} kt ; exact outflow {kt(D.F):.0f} kt = {100 * kt(D.F) / E:.0f} % ; outflow with the wind of the method {kt(D.F_masse):.0f} kt = {100 * kt(D.F_masse) / E:.0f} % ; "
          f"expected deposition {kt(D.dep):.0f} kt = {100 * kt(D.dep) / E:.0f} % ; change of the mass in the box {(D.M.iloc[-1] - D.M.iloc[0]) / 1e3:+.0f} kt",
          f"   at 09 and 12 UTC only : emission {kt(D.vrai[sat]):.0f} kt ; exact outflow {100 * kt(D.F[sat]) / kt(D.vrai[sat]):.0f} % ; with the wind of the method {100 * kt(D.F_masse[sat]) / kt(D.vrai[sat]):.0f} %",
          f"   slope used by the twin test, 09 and 12 UTC : exact outflow {pente(D.F):.3f} ; wind of the method {pente(D.F_masse):.3f} (R_mass of jumeau_bilan.txt)",
          "   by hour (UTC), emission kt      : " + " ; ".join(f"{a:02d} {kt(g):.0f}" for a, g in D.vrai.groupby(h)),
          "   by hour (UTC), exact outflow kt : " + " ; ".join(f"{a:02d} {kt(g):.0f}" for a, g in D.F.groupby(h))]
(B / "synthese/controles/jumeau_decomposition.txt").write_text("\n".join(L) + "\n"); print("\n".join(L))
