"""Check made during the audit of 19/12/2026. section 4 / figure 3 : heure des débuts (part 06–11 UTC par fenêtre), où tombent les débuts gardés (Bodélé + bordure SO
contre ailleurs), vent médian ; carte A : jours d'épisode qui dominent le comptage."""
import pandas as pd, numpy as np
from pathlib import Path; B = Path(__file__).resolve().parents[2]
A = pd.read_csv(B / "synthese/debuts_soulevement_saisons.csv", parse_dates=["t"])
G = A[A.garde]; P = G[~G.fenetre.str.startswith("F5")]
print("part 06–11 UTC par fenêtre poussière (débuts gardés) :", {f[:3]: round(100 * g.heure_utc.between(6, 11).mean()) for f, g in P.groupby("fenetre")}, "; réunies", round(100 * P.heure_utc.between(6, 11).mean(), 1))
print("U10 médian (4 fenêtres poussière, gardés) :", P.U10_era5.median())
J = A[A.garde & A.heure_utc.between(6, 16)]
bod = (J.lat.between(16.3, 17.7) & J.lon.between(16.5, 19.0)) | (J.lat.between(15.5, 17.5) & J.lon.between(14.5, 16.5))
cx = J.lat.between(15.5, 18.0) & J.lon.between(14.5, 19.5)
print(f"débuts de jour (5 fenêtres, carte A) : {len(J)} ; Bodélé + bordure SO {bod.sum()} ({100 * bod.mean():.0f} %) ; complexe 15,5–18 N 14,5–19,5 E {cx.sum()} ({100 * cx.mean():.0f} %) ; à l'ouest de 12 E {int((J.lon < 12).sum())} ({100 * (J.lon < 12).mean():.0f} %)")
d = J.t.dt.normalize().value_counts(); print("jours qui portent le plus de débuts :", {f"{k:%d/%m/%Y}": v for k, v in d.head(5).items()}, f"; 5 jours = {100 * d.head(5).sum() / len(J):.0f} % des débuts")
dc = J[cx].t.dt.normalize().value_counts(); print("complexe : jours avec débuts", len(dc), "; 3 premiers jours =", f"{100 * dc.head(3).sum() / cx.sum():.0f} %")
