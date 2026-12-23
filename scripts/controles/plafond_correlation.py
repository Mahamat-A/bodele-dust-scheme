"""Highest rank correlation that the many days without observed dust allow, for the three readings of the airport reports (22/12/2026, after the independent review of version 2.0.0).
The lower limit is 0 on every day without dust. These ties lower the correlation, so the same threshold (0.4) is not equally strict for the three readings.
Ceiling = rank correlation of E1 with the same observed values put in the best possible order. Test days of Section 6. Output: synthese/controles/plafond_correlation.txt"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import spearmanr
B = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(B / "scripts")); import fourchette_observee_v3 as f3
rs = lambda a, b: spearmanr(a, b).statistic; d = f3.jours(); V3 = pd.read_csv(B / "synthese/fourchette_v3_jours.csv", index_col=0, parse_dates=True)
VAR = {"dust seen at midday": V3.desert_bas, "same, METAR reports only": f3.basse(d, f3.indice(9, 16, True))[2], "dust seen 06-18 UTC": f3.basse(d, f3.indice(6, 18), f3.clair(6, 18, 6))[2]}
D = pd.read_csv(B / "synthese/lien_ndjamena_v3.csv", index_col=0, parse_dates=True); D = D[D.test].dropna(subset=["E1", "N"]); L = []
for k, v in VAR.items():
    x = D.join(v.rename("y"), how="inner").dropna(subset=["y"]); a, m = rs(x.E1, x.y), rs(np.sort(x.E1), np.sort(x.y)); L.append(f"{k:26s} {len(x)} d, {int((x.y == 0).sum())} without observed dust : E1 {a:+.2f} ; ceiling {m:+.2f} ; ratio {a / m:.2f}")
txt = "\n".join(L); print(txt); (B / "synthese/controles/plafond_correlation.txt").write_text(txt + "\n")
