"""Critères 9 refaits avec la fourchette observée v2 (fourchette_observee_v2.py ; règle réparée du 15/12/2026 20h44, APRÈS COUP).
Mêmes parts WRF qu'avant (rien n'est recalculé côté modèle) ; seule la fourchette observée change. Variantes S = 6 (principale), 7, 8 km ;
part WRF « toutes heures » (règle du 08/12) et « mêmes jours valides » (défaut A5).
  - bords seuls F1–F3 : J0, J1, J2 (recalculé / écrit), J3 (×9,8 / ×6,9), depuis combinaison_bords_horaire.csv ;
  - v3 F2 (AFWA) : part WRF de critere9.md (α_essai 368,705 → 73/92/124 %) remise à l'échelle de α publié 239,85 et de α recalé avec l'optique de Kok 343,5.
Sortie : synthese/criteres9_v2.txt
"""
from pathlib import Path
import sys
import numpy as np, pandas as pd
SUF = "_wwmetar" if "--ww-metar" in sys.argv else ""   # variante de sensibilité (temps présent des METAR seuls)
B = Path(__file__).resolve().parents[1]; F = (0.57, 0.72, 0.97)
W = {"F1": ("runs_bords/2020-21_propre/wrf", "2021-01-06", "2021-01-19", 9.8, 6.9),
     "F2": ("runs_bords/2020-21_poussiere/wrf", "2021-03-18", "2021-03-31", 6.8, 4.8),
     "F3": ("runs_bords/2021-22_propre/wrf", "2021-12-19", "2022-01-01", 14.3, 10.1)}
J = {S: pd.read_csv(B / f"synthese/fourchette_v2_jours_S{S}{SUF}.csv", index_col=0, parse_dates=True) for S in (6, 7, 8)}
def fourchette(S, a, b):
    g = J[S][a:b]; lo = 100 * g.desert_bas.sum() / g.pm.sum() if g.desert_bas.notna().all() else np.nan
    return lo, 100 * g.desert_haut.sum() / g.pm_local.sum(), g.index
def juge(w, lo, hi):
    if np.isnan(lo): return "indéfini" if w[0] <= hi else "échec"
    return "RÉUSSI" if (w[2] >= lo and w[0] <= hi) else "échec"
L = [("VARIANTE ww = METAR seuls — " if SUF else "") + "Critères 9 avec la fourchette observée v2 (après coup ; S = 6 km principale). Part WRF bas/central/haut (%).", ""]
bilan = {}
for n, (r, a, b, kj2, kj2e) in W.items():
    h = pd.read_csv(B / r / "combinaison_bords_horaire.csv", index_col=0, parse_dates=True); h.index = h.index.tz_convert(None)
    cas = [("J0 bords seuls", 0, 1), ("J1 C tel quel", 1, 1), (f"J2 ×{kj2} (recalculé)", kj2, 1), (f"J2 ×{kj2e} (écrit)", kj2e, 1), ("J3 ×9,8 (recalculé)", 9.8, 1), ("J3 ×6,9 (écrit)", 6.9, 1)]
    L.append(f"=== {n} ({a} → {b}) — fourchettes v2 : " + " ; ".join(f"S{S} {fourchette(S, a, b)[0]:.0f}–{fourchette(S, a, b)[1]:.0f} %" for S in (6, 7, 8)) + "   (v1 : voir combinaison_bords.md)")
    for lab, k, bw in cas:
        for mode in ("toutes heures", "jours valides"):
            hh = h if mode == "toutes heures" else h[h.index.normalize().isin(fourchette(6, a, b)[2])]
            d1 = k * hh.maison + bw * hh.bords; w = [100 * f * d1.sum() / hh.obs.sum() for f in F]
            v = {S: juge(w, *fourchette(S, a, b)[:2]) for S in (6, 7, 8)}
            bilan[(n, lab, mode)] = v
            L.append(f"  {lab:22s} [{mode:13s}] {w[0]:4.0f} / {w[1]:4.0f} / {w[2]:4.0f}  →  S6 {v[6]:8s} S7 {v[7]:8s} S8 {v[8]}")
L.append("\nRègle « J3 réussit sur ≥ 2 fenêtres sur 3 » (écrite le 13/12 ; facteurs recalculés ×9,8 = lecture prévue ; ×6,9 à côté) :")
for lab in ("J3 ×9,8 (recalculé)", "J3 ×6,9 (écrit)"):
    for mode in ("toutes heures", "jours valides"):
        for S in (6, 7, 8):
            r_ = [bilan[(n, lab, mode)][S] for n in W]; nok = sum(x == "RÉUSSI" for x in r_)
            L.append(f"  {lab:20s} [{mode:13s}] S{S} : F1 {r_[0]}, F2 {r_[1]}, F3 {r_[2]} → {nok}/3" + (" (indéfini en partie)" if "indéfini" in r_ else ""))
# v3 F2 (AFWA)
lo, hi, _ = fourchette(6, "2021-03-18", "2021-03-31")
L.append("\n=== v3 F2 (AFWA, publié dans la v1.0.0) — fourchettes v2 : " + " ; ".join(f"S{S} {fourchette(S, '2021-03-18', '2021-03-31')[0]:.0f}–{fourchette(S, '2021-03-18', '2021-03-31')[1]:.0f} %" for S in (6, 7, 8)))
for lab, al in (("α publié 239,85 (ancienne optique)", 239.85), ("α recalé avec l'optique de Kok 343,5", 343.5)):
    w = [x * al / 368.705 for x in (73.0, 92.0, 124.0)]
    L.append(f"  {lab:38s} {w[0]:.0f} / {w[1]:.0f} / {w[2]:.0f} %  →  " + "  ".join(f"S{S} {juge(w, *fourchette(S, '2021-03-18', '2021-03-31')[:2])}" for S in (6, 7, 8)))
txt = "\n".join(L); print(txt); (B / f"synthese/criteres9_v2{SUF}.txt").write_text(txt + "\n")
