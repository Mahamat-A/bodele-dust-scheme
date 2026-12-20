"""V4 (règles du 14/12/2026 05h40) : répartition verticale de la poussière vue par CALIOP (niveau 2, profils 5 km, V5-00) contre WRF et CAMS.
Profils CALIOP à moins de 300 km de la ligne Bodélé (17,0 N 18,0 E) – N'Djamena (12,13 N 15,05 E), dans 11–18,5 N / 13–20 E.
CALIOP : extinction 532 nm des cases classées aérosol (type de case = 3) de sous-type « poussière » (2) ou « poussière polluée » (5) ;
  autres cases = 0 ; profils avec un nuage (type 2) sous 10 km écartés ; hauteur = altitude − altitude moyenne du sol du profil.
WRF (maison C ×9,8, + bords pour F3) et CAMS : extinction de poussière = Σ ρ·m_i·MEE_i (MEE de Kok par classe WRF ; CAMS converti dans les
  5 classes de WRF par la matrice des bords), au point de grille et à l'échéance les plus proches (≤ 1 h 30) de chaque profil CALIOP.
Mesures : part de l'extinction > 1,5 km et > 3 km, hauteur moyenne pondérée par l'extinction ; zones nord (≥ 15 N, Bodélé) et sud (< 15 N).
-> synthese/verif_calipso.txt, verif_calipso_profils.npz"""
import glob, re
from pathlib import Path
import numpy as np, pandas as pd, netCDF4, xarray as xr
from pyhdf.SD import SD, SDC

B = Path(__file__).resolve().parents[1]; G, R = 9.81, 287.0
MEE = np.array([1.327, 0.459, 0.268, 0.145, 0.085])                       # m²/g
M = np.array([[1, 0, 0, 0, 0], [1, 0, 0, 0, 0], [0.034, 0.190, 0.165, 0.224, 0.388]])
FEN = {"F1": "2020-21_propre", "F2": "2020-21_poussiere", "F3": "2021-22_propre"}
JOURS = {"F1": (pd.Timestamp("2021-01-06"), pd.Timestamp("2021-01-19")), "F2": (pd.Timestamp("2021-03-18"), pd.Timestamp("2021-03-31")),
         "F3": (pd.Timestamp("2021-12-19"), pd.Timestamp("2022-01-01"))}
P1, P2 = np.array([17.0, 18.0]), np.array([12.13, 15.05])
Z = np.arange(0, 10001, 100.0)


def dist_segment_km(la, lo):
    """distance (km) au segment P1–P2 (approximation plane, cos(lat) à 14,5 N)."""
    k = np.cos(np.radians(14.5)); a = np.c_[la, lo * k]; p, q = P1 * [1, k], P2 * [1, k]
    t = np.clip(((a - p) @ (q - p)) / ((q - p) @ (q - p)), 0, 1)
    return np.hypot(*(a - (p + t[:, None] * (q - p))).T) * 111.2


def lire(f):
    h = SD(str(f), SDC.READ)
    g = lambda n: h.select(n).get()
    la, lo, tt = g("Latitude")[:, 1], g("Longitude")[:, 1], g("Profile_UTC_Time")[:, 1]
    ext = g("Extinction_Coefficient_532").astype(float); avd = g("Atmospheric_Volume_Description")[:, :, 0].astype(int)
    sfc = g("DEM_Surface_Elevation")[:, 2] * 1000.0                 # km -> m (moyenne du MNT sur les 5 km)
    alt = g("Lidar_Data_Altitudes")[0] * 1000.0                      # m, du haut vers le bas
    h.end()
    t = [pd.Timestamp(f"20{int(x):06d}") + pd.Timedelta(days=x % 1) for x in tt]
    ftype, sub = avd & 7, (avd >> 9) & 7
    return la, lo, pd.DatetimeIndex(t), ext, ftype, sub, sfc, alt


def wrf_ext(run, t, la, lo):
    f = sorted(glob.glob(str(run / f"wrfout_d01_{t:%Y-%m-%d}_*")))[0]
    with netCDF4.Dataset(f) as d:
        T = pd.to_datetime(["".join(x.astype(str)) for x in d["Times"][:]], format="%Y-%m-%d_%H:%M:%S"); k = int(np.argmin(abs(T - t)))
        if abs(T[k] - t) > pd.Timedelta(minutes=90):
            return None
        XL, XO = d["XLAT"][0], d["XLONG"][0]; j, i = np.unravel_index(((XL - la) ** 2 + (XO - lo) ** 2).argmin(), XL.shape)
        zw = (d["PH"][k, :, j, i] + d["PHB"][k, :, j, i]) / G; zm = 0.5 * (zw[1:] + zw[:-1]) - d["HGT"][0, j, i]
        p = d["P"][k, :, j, i] + d["PB"][k, :, j, i]; tk = (d["T"][k, :, j, i] + 300) * (p / 1e5) ** 0.2857
        rho = p / (R * tk * (1 + 0.61 * d["QVAPOR"][k, :, j, i]))
        e = sum(np.asarray(d[f"DUST_{n + 1}"][k, :, j, i]) * MEE[n] for n in range(5)) * rho * 1e-6 * 1e3   # µg/m³·m²/g -> km⁻¹
    return np.interp(Z, zm, e, right=0)


def cams_ext(c, t, la, lo, hgt):
    tc = pd.DatetimeIndex(c.valid_time.values); k = int(np.argmin(abs(tc - t)))
    if abs(tc[k] - t) > pd.Timedelta(minutes=90):
        return None
    s = c.isel(valid_time=k).sel(latitude=la, longitude=lo, method="nearest")
    p = s.pressure_level.values * 100.0; o = np.argsort(-p); p = p[o]
    q = np.stack([s[v].values[o] for v in ("aermr04", "aermr05", "aermr06")]) * 1e9          # µg/kg (3, np)
    mee_c = M @ MEE                                                                          # MEE par classe CAMS via la conversion des bords
    z = s.z.values[o] / G
    tv = G * np.diff(z) / (R * np.log(p[:-1] / p[1:])); pm = np.sqrt(p[:-1] * p[1:])
    qm = 0.5 * (q[:, 1:] + q[:, :-1]); e = (mee_c[:, None] * qm).sum(0) * pm / (R * tv) * 1e-3     # km⁻¹
    zm = 0.5 * (z[1:] + z[:-1]) - hgt; ok = zm > 0
    return np.interp(Z, zm[ok], e[ok], left=e[ok][0], right=0)


def stats(e):
    s = np.trapezoid(e, Z)
    return (np.trapezoid(np.where(Z >= 1500, e, 0), Z) / s, np.trapezoid(np.where(Z >= 3000, e, 0), Z) / s, np.trapezoid(e * Z, Z) / s / 1000,
            s / 1000) if s > 0 else (np.nan,) * 4


acc, L = {}, ["V4 — CALIOP (poussière + poussière polluée) contre WRF et CAMS, profils colocalisés (extinction 532/550 nm)", ""]
cams = {fn: xr.open_dataset(B / f"donnees/cams_poussiere_3d/cams_eac4_pous3d_{nom}.nc") for fn, nom in FEN.items()}
for f in sorted(glob.glob(str(B / "donnees/calipso/*.hdf"))):
    tf = pd.Timestamp(re.search(r"(\d{4}-\d\d-\d\d)T", f).group(1))
    fn = "F1" if tf.month == 1 else ("F2" if tf.month == 3 else "F3")
    if not (JOURS[fn][0] <= tf <= JOURS[fn][1]):
        continue                                                           # mise en route du modèle exclue (mêmes jours que l'étape 7)
    la, lo, t, ext, ft, sub, sfc, alt = lire(f)
    sel = np.where((la >= 11) & (la <= 18.5) & (lo >= 13) & (lo <= 20) & (dist_segment_km(la, lo) <= 300))[0]
    jour = "jour" if f.endswith("ZD.hdf") else "nuit"
    run = B / f"runs_maison/{FEN[fn]}/wrf"; rb = B / f"runs_bords/{FEN[fn]}/wrf"
    for n in sel:
        h = alt - sfc[n]
        if np.any((ft[n] == 2) & (h < 10000) & (h > 0)):
            continue                                                       # nuage
        e = np.where((ft[n] == 3) & np.isin(sub[n], (2, 5)) & (ext[n] >= 0), ext[n], 0.0)
        oc = np.interp(Z, h[::-1], e[::-1], left=0, right=0)
        w = wrf_ext(run, t[n], la[n], lo[n])
        if w is None:
            continue
        w = 9.8 * w + (wrf_ext(rb, t[n], la[n], lo[n]) if (fn == "F3" and rb.exists()) else 0)   # bords en F3 seulement, comme la figure 13 publiée (audit C-m7)
        ca = cams_ext(cams[fn], t[n], la[n], lo[n], sfc[n])
        if ca is None:
            continue
        zone = "nord (Bodélé)" if la[n] >= 15 else "sud (N'Djamena)"
        for src, prof in (("CALIOP", oc), ("WRF", w), ("CAMS", ca)):
            acc.setdefault((fn, zone, jour, src), []).append(prof)
    print(Path(f).name, len(sel), flush=True)
np.savez(B / "synthese/verif_calipso_profils.npz", Z=Z, **{"|".join(k): np.mean(v, 0) for k, v in acc.items()})
for k in sorted(acc):
    f15, f3, zm, aod = stats(np.mean(acc[k], 0))
    L.append(f"{k[0]} {k[1]:16s} {k[2]:4s} {k[3]:6s} n={len(acc[k]):4d}  > 1,5 km {100 * f15:4.0f} %  > 3 km {100 * f3:4.0f} %  "
             f"hauteur moyenne {zm:4.2f} km  épaisseur optique poussière {aod:5.3f}")
(B / "synthese/verif_calipso.txt").write_text("\n".join(L) + "\n"); print("\n".join(L))
