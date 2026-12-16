"""Étape 7, contrôles K1 et K1b (règles écrites le 11/12/2026 AVANT ce calcul), sur l'essai de 6 h (sorties d01 à chaque pas de 120 s).
K1  (code) : Σ ΔTOT_EDUST de WRF = Σ C × EROD × Q(U10) × dt recalculé avec les U10 / SMOIS / EROD de WRF, à 2 % près sur le d01.
K1b (carte) : même chose sur le complexe de Bodélé (15,5–18 N ; 14,5–19,5 E), avec S recalculé indépendamment (appliquer_erod_maison.s_wrf)
              au lieu d'EROD lu dans wrfinput : vérifie que la carte écrite est bien celle du schéma figé.
Q(U) = U³(1 + Ut/U)(1 − Ut²/U²) si U > Ut et SMOIS couche 1 ≤ 0,10 ; Ut = 9,9 ; C = dust_alpha × 1e-11 ; terre seulement (LANDMASK).
  controle_k1.py DOSSIER_RUN [DOMAINE=d01] [DOSSIER_ESSAI=essai_6h]   (amendement n° 3 : d02, essai_d02, sorties toutes les 2 min)
"""
import glob, re, sys
from pathlib import Path
import numpy as np, netCDF4
sys.path.insert(0, str(Path(__file__).resolve().parent))
import appliquer_erod_maison as am

run = Path(sys.argv[1]); UT = 9.9
DOM = sys.argv[2] if len(sys.argv) > 2 else "d01"; ESSAI = sys.argv[3] if len(sys.argv) > 3 else "essai_6h"
DT = 120.0 if DOM == "d01" else 40.0          # pas du modèle : l’émission est calculée à chaque pas (chem_driver.F l. 818)
C = float(re.search(r"dust_alpha\s*=\s*([\d.eE+-]+)", (run / "namelist.input").read_text()).group(1)) * 1e-11
with netCDF4.Dataset(run / f"wrfinput_{DOM}") as d:
    erod = np.asarray(d["EROD"][0]).sum(0)
fs = sorted(glob.glob(str(run / f"{ESSAI}/wrfout_{DOM}_*")))
E, U, SM, terre, la, lo = [], [], [], None, None, None
for f in fs:
    with netCDF4.Dataset(f) as d:
        E.append(np.asarray(d["TOT_EDUST"][:])); U.append(np.hypot(np.asarray(d["U10"][:]), np.asarray(d["V10"][:])))
        SM.append(np.asarray(d["SMOIS"][:, 0])); terre = np.asarray(d["LANDMASK"][0]) > 0.5
        la, lo = np.asarray(d["XLAT"][0]), np.asarray(d["XLONG"][0])
E, U, SM = np.concatenate(E), np.concatenate(U), np.concatenate(SM)
assert len(E) >= 100, f"seulement {len(E)} sorties : l'essai doit sortir le domaine à chaque pas de la chimie"
def Q(u, sm):
    q = np.where(u > UT, u ** 3 * (1 + UT / np.maximum(u, 1e-6)) * (1 - (UT / np.maximum(u, 1e-6)) ** 2), 0.0)
    return np.where(sm <= 0.10, q, 0.0)
dE = np.diff(E, axis=0)                                   # kg/m² entre deux sorties consécutives (un pas de 120 s)
Sind = am.s_wrf(la, lo)
boite = (la >= 15.5) & (la <= 18) & (lo >= 14.5) & (lo <= 19.5)
L = [f"Contrôles K1 / K1b (controle_k1.py) — {run} — {len(E)} sorties {DOM}, C = {C:.3g}, Ut = {UT}"]
for nom_u, uu, ss in (("U10 du même pas", U[1:], SM[1:]), ("U10 du pas précédent (diagnostic)", U[:-1], SM[:-1])):
    p_eros = C * erod[None] * Q(uu, ss) * DT * terre[None]
    p_ind = C * Sind[None] * Q(uu, ss) * DT * terre[None]
    w, a, b = dE[:, terre].sum(), p_eros[:, terre].sum(), p_ind[:, boite & terre].sum()
    wb = dE[:, boite & terre].sum()
    L.append(f"[{nom_u}] {DOM} : WRF {w:.4g} kg/m²·mailles ; formule (EROD) {a:.4g} → écart {100 * (w / a - 1) if a else np.nan:+.2f} %"
             f" | Bodélé : WRF {wb:.4g} ; formule (S indépendant) {b:.4g} → écart {100 * (wb / b - 1) if b else np.nan:+.2f} %")
w, a = dE[:, terre].sum(), (C * erod[None] * Q(U[1:], SM[1:]) * DT * terre[None])[:, terre].sum()
wb, b = dE[:, boite & terre].sum(), (C * Sind[None] * Q(U[1:], SM[1:]) * DT * terre[None])[:, boite & terre].sum()
ecart_eros = float(np.abs(Sind - erod)[terre].max())
k1 = a > 0 and abs(w / a - 1) <= 0.02
# Amendement n° 2 du 11/12 (PLAN_SUITE) : aucune émission prévue NI calculée pendant l'essai (WRF = formule = 0 exactement) → K1 accepté
# si le MÊME wrf.exe a réussi K1 avec émission sur une autre fenêtre (F2, synthese/controle_k1_F2_premier_essai.txt).
ref = Path(__file__).resolve().parents[1] / "synthese/controle_k1_F2_premier_essai.txt"
k1_ref = a == 0 and w == 0 and ref.exists() and "K1 : RÉUSSI" in ref.read_text()
if k1_ref:
    k1 = True
# Amendement du 11/12 (PLAN_SUITE) : sans émission à Bodélé pendant l'essai, K1b « par la carte » (EROD = S indépendant), si K1 réussi
k1b_emis = b > 0 and abs(wb / b - 1) <= 0.02
L.append(f"carte : écart max |S indépendant − EROD| sur terre = {ecart_eros:.2e} ; émission hors terre (doit être 0) : {dE[:, ~terre].sum():.3g}")
k1b = k1b_emis if b > 0 else (k1 and ecart_eros < 1e-5)
mode_b = "par l'émission" if b > 0 else "par la carte (amendement du 11/12)"
L.append(f"heures avec émission : {int((dE[:, terre].sum(1) > 0).sum())} pas sur {len(dE)}")
L.append(f"K1{' (par F2, amendement n° 2 : WRF = formule = 0 pendant l’essai)' if k1_ref else ''} : {'RÉUSSI' if k1 else 'ÉCHEC' if a > 0 else 'INDÉTERMINÉ (aucune émission prévue pendant l’essai)'} ; "
         f"K1b {mode_b} : {'RÉUSSI' if k1b else 'ÉCHEC'}")
print("\n".join(L)); (run / ("controle_k1.txt" if DOM == "d01" else f"controle_k1_{DOM}.txt")).write_text("\n".join(L) + "\n")
sys.exit(0 if (k1 and k1b) else 1)
