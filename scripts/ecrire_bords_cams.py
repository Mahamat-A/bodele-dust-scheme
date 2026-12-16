"""Expérience « bords seuls » (règles du 13/12/2026, PLAN_SUITE.md) : écrit la poussière CAMS EAC4 dans l'état initial (wrfinput d01, d02)
et dans les bords (wrfbdy d01, valeurs et tendances) d'une copie des fichiers d'entrée.
  ecrire_bords_cams.py DOSSIER_DESTINATION FENETRE DOSSIER_SORTIES_MAISON
  - DOSSIER_DESTINATION contient des COPIES de wrfinput_d01, wrfinput_d02, wrfbdy_d01 (modifiées sur place) ;
  - la pression de WRF aux bords vient des sorties d01 (P + PB, toutes les 3 h) de la simulation maison de la même fenêtre (même météo).
Conversion des classes (fixée avant) : CAMS 0,03–0,55 et 0,55–0,9 µm → DUST_1 ; CAMS 0,9–20 µm → 3,4 / 19,0 / 16,5 / 22,4 / 38,8 % dans DUST_1…5.
kg/kg × 1e9 → µg/kg ; bilinéaire horizontal ; linéaire en ln p vertical (bornes : valeurs extrêmes de CAMS).
"""
import glob, sys
from pathlib import Path
import numpy as np, pandas as pd, netCDF4, xarray as xr
from scipy.interpolate import RegularGridInterpolator

dst, nom, src = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
B = Path(__file__).resolve().parents[1]
M = np.array([[1, 0, 0, 0, 0], [1, 0, 0, 0, 0], [0.034, 0.190, 0.165, 0.224, 0.388]])
c = xr.open_dataset(B / f"donnees/cams_poussiere_3d/cams_eac4_pous3d_{nom}.nc")
tc = pd.to_datetime(c.valid_time.values, unit="s") if c.valid_time.dtype.kind in "iu" else pd.to_datetime(c.valid_time.values)
o = np.argsort(c.pressure_level.values); lnp = np.log(c.pressure_level.values[o] * 100.0)              # Pa, croissant
lat = c.latitude.values; lo = c.longitude.values; ol = np.argsort(lat); lat = lat[ol]
cams = np.stack([c[v].values[:, o][:, :, ol, :] for v in ("aermr04", "aermr05", "aermr06")], 1) * 1e9   # t, classe, p, lat, lon (µg/kg)
wrfb = np.einsum("tcpyx,cw->twpyx", cams, M)                                                            # t, 5 classes WRF, p, lat, lon


def dust_points(t, la, lon, p):
    """Poussière WRF (5, nz, npts) aux points (la, lon) de pression p (nz, npts) à l'instant t."""
    k = tc.get_loc(t); out = np.empty((5,) + p.shape)
    pts = np.column_stack([la.ravel(), lon.ravel()])
    for w in range(5):
        prof = np.stack([RegularGridInterpolator((lat, lo), wrfb[k, w, n], bounds_error=False, fill_value=None)(pts) for n in range(len(lnp))])  # (np, npts)
        lp = np.log(np.clip(p, np.exp(lnp[0]), np.exp(lnp[-1])))
        for q in range(p.shape[1]):
            out[w, :, q] = np.interp(lp[:, q], lnp, prof[:, q])
    return np.clip(out, 0, None)


def pression_maison(t):
    f = sorted(glob.glob(str(src / f"wrfout_d01_{t:%Y-%m-%d}_*")))
    with netCDF4.Dataset(f[0]) as d:
        tt = pd.to_datetime(["".join(x.astype(str)) for x in np.asarray(d["Times"][:])], format="%Y-%m-%d_%H:%M:%S")
        k = list(tt).index(t)
        return np.asarray(d["P"][k]) + np.asarray(d["PB"][k])


# --- état initial d01 et d02
for dom in ("d01", "d02"):
    with netCDF4.Dataset(dst / f"wrfinput_{dom}", "r+") as d:
        t0 = pd.Timestamp("".join(np.asarray(d["Times"][0]).astype(str)).replace("_", " "))
        la, lon = np.asarray(d["XLAT"][0]), np.asarray(d["XLONG"][0]); p = np.asarray(d["P"][0]) + np.asarray(d["PB"][0])
        nz, ny, nx = p.shape
        v = dust_points(t0, la, lon, p.reshape(nz, -1)).reshape(5, nz, ny, nx)
        for w in range(5):
            d[f"DUST_{w + 1}"][0] = v[w]
        d.setncattr("POUSSIERE_INITIALE", f"CAMS EAC4 {t0}")
        print(dom, "état initial", t0, "DUST_1 max", round(float(v[0].max()), 1), "µg/kg ; colonne moyenne des 5 classes", round(float(v.mean()), 2))

# --- bords d01
with netCDF4.Dataset(dst / "wrfinput_d01") as d:
    la, lon = np.asarray(d["XLAT"][0]), np.asarray(d["XLONG"][0])
with netCDF4.Dataset(dst / "wrfbdy_d01", "r+") as b:
    T = pd.to_datetime(["".join(x.astype(str)) for x in np.asarray(b["Times"][:])], format="%Y-%m-%d_%H:%M:%S")
    dt = (T[1] - T[0]).total_seconds(); tous = list(T) + [T[-1] + pd.Timedelta(seconds=dt)]
    bw = b.dimensions["bdy_width"].size
    ny, nx = la.shape
    cotes = {"XS": (slice(None), np.arange(bw)), "XE": (slice(None), nx - 1 - np.arange(bw)),
             "YS": (np.arange(bw), slice(None)), "YE": (ny - 1 - np.arange(bw), slice(None))}
    V = {s: [] for s in cotes}
    for t in tous:
        p = pression_maison(t); nz = p.shape[0]
        for s, (jj, ii) in cotes.items():
            if s in ("XS", "XE"):
                lat_s, lon_s, p_s = la[:, ii].T, lon[:, ii].T, p[:, :, ii].transpose(0, 2, 1)       # (bw, ny), p (nz, bw, ny)
            else:
                lat_s, lon_s, p_s = la[jj, :], lon[jj, :], p[:, jj, :]                               # (bw, nx), p (nz, bw, nx)
            v = dust_points(t, lat_s, lon_s, p_s.reshape(nz, -1)).reshape((5, nz) + lat_s.shape)      # (5, nz, bw, n)
            V[s].append(v.transpose(0, 2, 1, 3))                                                     # (5, bw, nz, n)
    for s in cotes:
        A = np.stack(V[s], 1)                                                                        # (5, temps+1, bw, nz, n)
        for w in range(5):
            b[f"DUST_{w + 1}_B{s}"][:] = A[w, :-1]
            b[f"DUST_{w + 1}_BT{s}"][:] = (A[w, 1:] - A[w, :-1]) / dt
        print("bord", s, "DUST_1 moyen", round(float(A[0].mean()), 2), "µg/kg ; max", round(float(A[0].max()), 1))
    b.setncattr("POUSSIERE_BORDS", f"CAMS EAC4 {nom}")
print("fini")
