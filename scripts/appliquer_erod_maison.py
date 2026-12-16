"""Étape 7 (11/12/2026) : écrit la carte S du schéma maison dans EROD de wrfinput_d01 / d02 (modifie sur place).
S est calculé EXACTEMENT comme dans le schéma figé (calage_amplitude.py, lien_ndjamena_v2.py) :
  freq = nan_to_num(carte_sources_1deg_A5fen.npy) (cases vides = 0), 0 hors de 10–23 N / 3–26 E ;
  K = moyenne des valeurs > 0 de freq sur la grille ERA5 0,25° (28→0 N, 0→32 E) ; S = freq / K.
Sur la grille WRF : S de la case de 1° contenant le centre de la maille. EROD classe 1 = S, classes 2 et 3 = 0.
  appliquer_erod_maison.py DOSSIER_RUN
"""
import sys
from pathlib import Path
import numpy as np, netCDF4

B = Path(__file__).resolve().parents[1]
FREQ = np.nan_to_num(np.load(B / "synthese/carte_sources_1deg_A5fen.npy"))


def s_brut(la, lo):
    dom = (la >= 10) & (la < 23) & (lo >= 3) & (lo < 26)
    iy, ix = np.clip(np.floor(la - 10).astype(int), 0, 12), np.clip(np.floor(lo - 3).astype(int), 0, 22)
    return np.where(dom, FREQ[iy, ix], 0.0)


ELA, ELO = np.meshgrid(np.linspace(28, 0, 113), np.linspace(0, 32, 129), indexing="ij")
_se = s_brut(ELA, ELO)
K = float(_se[_se > 0].mean())


def s_wrf(la, lo):
    return s_brut(la, lo) / K


if __name__ == "__main__":
    run = Path(sys.argv[1])
    for dom in ("d01", "d02"):
        with netCDF4.Dataset(run / f"wrfinput_{dom}", "r+") as d:
            if getattr(d, "EROD_MAISON", "non") == "oui":
                print(dom, "déjà appliqué"); continue
            la, lo = np.asarray(d["XLAT"][0]), np.asarray(d["XLONG"][0])
            S = s_wrf(la, lo)
            e = np.zeros_like(np.asarray(d["EROD"][0])); e[0] = S
            d["EROD"][0] = e
            d.setncattr("EROD_MAISON", "oui")
            print(dom, f"K = {K:.4f} ; mailles S > 0 : {(S > 0).sum()} ; S max {S.max():.3f} ; S moyen (S > 0) {S[S > 0].mean():.3f}")
