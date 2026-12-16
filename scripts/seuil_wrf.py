"""Étape 7 — seuil Ut pour le vent 10 m de WRF (règle écrite le 11/12/2026 dans PLAN_SUITE, AVANT ce calcul).
Simulation F5 existante (test 2, fenêtre de la carte, pas de test) ; mailles du complexe de Bodélé (15,5–18 N ; 14,5–19,5 E) où S > 0 ;
toutes les 3 h de la période analysée (09–22/12/2022). p = part des U10 ERA5 ≤ 9,2 ; Ut_WRF = quantile p des U10 WRF.
Si |Ut_WRF − 9,2| ≤ 0,3 m/s → 9,2 gardé.
"""
import glob
from pathlib import Path
import numpy as np, pandas as pd, xarray as xr, netCDF4

B = Path(__file__).resolve().parents[1]
S = np.load(B / "synthese/carte_sources_1deg_A5fen.npy")          # 10–23 N, 3–26 E, 1°
def s_de(lat, lon):
    iy = np.floor(lat - 10).astype(int); ix = np.floor(lon - 3).astype(int)
    ok = (iy >= 0) & (iy < S.shape[0]) & (ix >= 0) & (ix < S.shape[1])
    out = np.zeros(np.shape(lat)); out[ok] = S[iy[ok], ix[ok]]
    return out
boite = lambda la, lo: (la >= 15.5) & (la <= 18) & (lo >= 14.5) & (lo <= 19.5)
D0, D1 = "2022-12-09", "2022-12-22 21:00"

# WRF d01
uw = []
for f in sorted(glob.glob(str(B / "tests/2022-23_propre_A300_veg/wrf/wrfout_d01_*"))):
    with netCDF4.Dataset(f) as d:
        la, lo = np.asarray(d["XLAT"][0]), np.asarray(d["XLONG"][0])
        m = boite(la, lo) & (s_de(la, lo) > 0)
        tt = pd.to_datetime(["".join(x.astype(str)) for x in np.asarray(d["Times"][:])], format="%Y-%m-%d_%H:%M:%S")
        u, v = np.asarray(d["U10"][:]), np.asarray(d["V10"][:])
        for k, t in enumerate(tt):
            if pd.Timestamp(D0) <= t <= pd.Timestamp(D1) and t.hour % 3 == 0:
                uw.append((t, np.hypot(u[k], v[k])[m]))
tw = {t for t, _ in uw}
nw = int(m.sum())

# ERA5
ds = xr.open_dataset(B / "era5/era5_2022-23_propre_sfc.grib", engine="cfgrib", backend_kwargs={"indexpath": ""})
U = np.hypot(ds["u10"], ds["v10"])
LA, LO = np.meshgrid(ds.latitude.values, ds.longitude.values, indexing="ij")
me = boite(LA, LO) & (s_de(LA, LO) > 0)
te = pd.to_datetime(ds.time.values) if ds.time.size > 1 else pd.to_datetime(ds.valid_time.values).ravel()
ue = [(t, U.values[k][me]) for k, t in enumerate(te) if t in tw]
commun = {t for t, _ in ue}
xw = np.concatenate([x for t, x in uw if t in commun]); xe = np.concatenate([x for _, x in ue])
p = float((xe <= 9.2).mean()); ut = float(np.quantile(xw, p))
garde = abs(ut - 9.2) <= 0.3
L = [f"Seuil pour WRF (seuil_wrf.py, {pd.Timestamp.now():%d/%m/%Y %H:%M}) — F5 test 2, 09–22/12/2022, complexe de Bodélé, S > 0",
     f"pas de temps communs : {len(commun)} ; mailles WRF d01 : {nw} ; points ERA5 : {int(me.sum())}",
     f"U10 moyen : ERA5 {xe.mean():.2f} m/s ; WRF {xw.mean():.2f} m/s ; 90e centile ERA5 {np.quantile(xe, .9):.2f} / WRF {np.quantile(xw, .9):.2f}",
     f"p = part ERA5 ≤ 9,2 m/s = {p:.3f} (dépassement {1 - p:.1%}) ; quantile WRF correspondant = {ut:.2f} m/s",
     f"RÈGLE : |{ut:.2f} − 9,2| = {abs(ut - 9.2):.2f} → " + ("≤ 0,3 : Ut = 9,2 gardé" if garde else f"> 0,3 : Ut_WRF = {ut:.1f} m/s")]
print("\n".join(L)); (B / "synthese/seuil_wrf.txt").write_text("\n".join(L) + "\n")
