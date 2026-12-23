"""Third prediction of origine_poussiere_observee_v3.py (P3) and its control (22/12/2026, reading of version 2.0.0).
P3, written before the calculation: on days when the air comes from the Bodele area, there is more observed dust if Bodele emitted the day before (E1 > 0).
Control, added afterwards: the same comparison on days when the air comes from the east. December-March, at least 3 of 4 trajectories.
Output: synthese/controles/origine_emission.txt. Needs only files of the repository."""
from pathlib import Path
import pandas as pd
B = Path(__file__).resolve().parents[2]
L = ["Observed dust (lower / upper limit, ug/m3) when Bodele emitted the day before (E1 > 0) or not (E1 = 0), by origin of the air, December-March"]
for lev in (925, 850):
    d = pd.read_csv(B / f"synthese/origine_poussiere_observee_v3_{lev}.csv", parse_dates=["t"]); d = d[d.t.dt.month != 11].dropna(subset=["bas"])
    for z, nom in (("Bodélé", "Bodele area"), ("Est", "east of it")):
        s = d[d[z] >= 0.75]
        L.append(f"{lev} hPa, air from {nom:12s} {len(s)} d : " + " ; ".join(f"{k} {len(x)} d, dust {x.bas.mean():.0f} / {x.haut.mean():.0f}, dust days {100 * (x.bas > 0).mean():.0f} %"
                 for k, x in (("E1 > 0", s[s.E1 > 0]), ("E1 = 0", s[s.E1 == 0]))))
(B / "synthese/controles/origine_emission.txt").write_text("\n".join(L) + "\n"); print("\n".join(L))
