"""Check made during the audit of 19/12/2026. « la nuit ne fait qu'environ 8 % de l'émission calculée en saison sèche » (section 4) : part de l'émission du complexe
de Bodélé (carte A, Ut 9,2, swvl1 ≤ 0,10) par heure UTC, (a) jours des 10 fenêtres (era5_sfc_fenetres.grib), (b) 5 saisons
nov.–mars entières (era5/saisons_seches). Nuit = 18, 21, 00, 03 UTC (définition de PLAN_SUITE 10/12) et variante 17–05 UTC."""
import glob, numpy as np, pandas as pd, eccodes
from pathlib import Path
B = Path(__file__).resolve().parents[2]
elat, elon = np.linspace(28, 0, 113), np.linspace(0, 32, 129); ELA, ELO = np.meshgrid(elat, elon, indexing="ij")
mB = (ELA >= 15.5) & (ELA <= 18.0) & (ELO >= 14.5) & (ELO <= 19.5); dom = (ELA >= 10) & (ELA < 23) & (ELO >= 3) & (ELO < 26)
fr = np.load(B / "synthese/carte_sources_1deg_A5fen.npy"); S = np.where(dom, np.nan_to_num(fr[np.clip((ELA - 10).astype(int), 0, 12), np.clip((ELO - 3).astype(int), 0, 22)]), 0.0); S /= S[S > 0].mean()
w = (S * np.cos(np.radians(ELA)))[mB]
def lire(fs):
    d = {}
    for f in fs:
        with open(f, "rb") as fh:
            while (g := eccodes.codes_grib_new_from_file(fh)) is not None:
                nm = eccodes.codes_get(g, "shortName")
                if nm in ("10u", "10v", "swvl1"):
                    t = pd.Timestamp(str(eccodes.codes_get(g, "dataDate")) + f"{eccodes.codes_get(g, 'dataTime'):04d}")
                    d[(nm, t)] = eccodes.codes_get_values(g).reshape(113, 129)[mB]
                eccodes.codes_release(g)
    out = {}
    for (nm, t) in list(d):
        if nm == "10u" and ("10v", t) in d and ("swvl1", t) in d:
            U = np.hypot(d[("10u", t)], d[("10v", t)]); Q = np.where(U > 9.2, U ** 3 * (1 + 9.2 / U) * (1 - (9.2 / np.maximum(U, 1e-6)) ** 2), 0.0); Q[d[("swvl1", t)] > 0.10] = 0
            out[t] = (Q * w).sum()
    return pd.Series(out).sort_index()
for nom, fs in (("10 fenêtres", [B / "era5/era5_sfc_fenetres.grib"]), ("5 saisons nov–mars", sorted(glob.glob(str(B / "era5/saisons_seches/sfc_*.grib"))))):
    e = lire(fs); h = e.groupby(e.index.hour).sum(); p = 100 * h / h.sum()
    print(f"{nom}: " + ", ".join(f"{k:02d} h {v:.1f} %" for k, v in p.items()) + f" ; nuit 18–03 UTC {p[[18, 21, 0, 3]].sum():.1f} %")
    dm = e[e.index.month != 11]; h2 = dm.groupby(dm.index.hour).sum(); print(f"   déc–mars seulement : nuit 18–03 UTC {100 * h2[[18, 21, 0, 3]].sum() / h2.sum():.1f} %")
