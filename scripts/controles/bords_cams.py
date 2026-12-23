"""Size of the CAMS dust used at the boundaries, and height of the pressure levels, at N'Djamena (report, Sections 6 and 8).
1) share of the CAMS dust mass in its two fine classes (0.03-0.55 and 0.55-0.9 um) between 925 and 1000 hPa, three windows ;
2) range of the boundary share of PM2.5 if (a) the fine CAMS dust is right: size bin 1 of the boundary run (both fine classes and 3.4 % of the coarse one, taken as
   0.9-1.0 um: ecrire_bords_cams.py), cut at 2.5 um aerodynamic for a shape factor of 1.0 / 1.2 / 1.4, mass inside each class distributed as in Kok (2011) ; (b) the total CAMS dust is right: PM2.5 = 10 to 15 % of total dust (Bamako, Garrison et al., 2014: 14 % of TSP) ;
   for (b), the total is taken in two ways: from the CAMS classes, or from the five size bins of the boundary run itself (wrfout) ;
3) height of 925 and 850 hPa above N'Djamena (ground at 295 m).
Output: synthese/controles/bords_cams.txt. Not in the repository: donnees/cams_poussiere_3d (CAMS EAC4), runs_bords/*/wrf/wrfout_d02_*."""
from pathlib import Path
import glob, netCDF4
import numpy as np, pandas as pd, xarray as xr
from scipy.special import erf
B = Path(__file__).resolve().parents[2]; (B / "synthese/controles").mkdir(exist_ok=True)
W = {"F1": ("2020-21_propre", "2021-01-06", "2021-01-19"), "F2": ("2020-21_poussiere", "2021-03-18", "2021-03-31"), "F3": ("2021-22_propre", "2021-12-19", "2022-01-01")}
P = pd.read_csv(B / "synthese/poussiere_wrf_horaire.csv", index_col=0, parse_dates=True); T = (B / "synthese/parts_wrf_v3.txt").read_text()
obs = pd.read_csv(B / "synthese/parts_wrf_v3_jours.csv", index_col=0, parse_dates=True); L = []
import sys; sys.path.insert(0, str(B / "scripts")); import fourchette_observee_v3 as f3
ok = (f3.a0.qc == 0).values | f3.conf; o = f3.a0.pm25[ok].clip(upper=985); o = o[~o.index.duplicated()].rename("obs"); env = []
for n, (w, a, b) in W.items():
    kok = lambda D: D * (1 + erf(np.log(D / 3.4) / (np.sqrt(2) * np.log(3.0)))) * np.exp(-(D / 12.0) ** 3)
    def sous(a_, b_, c_):      # share of the mass of the class of radius a_-b_ (um) below the radius c_ ; dV/dlnD of Kok (2011)
        x = np.linspace(np.log(a_), np.log(b_), 2001); y = kok(2 * np.exp(x)); return float(y[x <= np.log(c_)].sum() / y.sum())
    d = xr.open_dataset(B / f"donnees/cams_poussiere_3d/cams_eac4_pous3d_{w}.nc").sel(latitude=12.13, longitude=15.06, method="nearest").sel(valid_time=slice(a, b + " 23:59")).load()
    s = d.sel(pressure_level=[1000, 950, 925]); c1, c2, c3 = [float(s[v].mean()) for v in ("aermr04", "aermr05", "aermr06")]; fin = (c1 + c2) / (c1 + c2 + c3)
    z = {p: float(d.z.sel(pressure_level=p).mean()) / 9.80665 - 295 for p in (925, 850)}
    x = P[P.window == n].join(o, how="inner").dropna(subset=["obs"]); base = 100 * x.boundaries_d1.sum() / x.obs.sum()
    bin1 = c1 + c2 + 0.034 * c3; coupe = [1.25 / np.sqrt(2.5 / chi) for chi in (1.0, 1.2, 1.4)]; f_ = [(c1 + c2 * sous(0.55, 0.9, r) + 0.034 * c3 * sous(0.9, 1.0, r)) / bin1 for r in coupe]
    A = [base * f for f in f_]; T_ = [base * (c1 + c2 + c3) / bin1 * q for q in (0.10, 0.15)]; R = []
    for f in sorted(glob.glob(str(B / f"runs_bords/{w}/wrf/wrfout_d02_*"))):
        if not a <= f[-19:-9] <= b: continue
        with netCDF4.Dataset(f) as q:
            if not R: jy, ix = np.unravel_index(((q["XLAT"][0] - 12.1348) ** 2 + (q["XLONG"][0] - 15.0557) ** 2).argmin(), q["XLAT"].shape[1:])
            g_ = lambda v: np.asarray(q[v][:, 0, jy, ix]); p_ = g_("P") + g_("PB"); rho = p_ / (287 * (g_("T") + 300) * (p_ / 1e5) ** 0.2857 * (1 + 0.608 * g_("QVAPOR")))
            R.append(pd.Series(sum(g_(f"DUST_{k}") for k in range(1, 6)) * rho, index=pd.to_datetime([b"".join(t_.data).decode().replace("_", " ") for t_ in q["Times"][:]])))
    y = x.join(pd.concat(R).rename("tot"), how="inner"); U_ = [100 * y.tot.sum() / y.obs.sum() * q for q in (0.10, 0.15)]; env += A + T_ + U_
    L.append(f"{n} : fine classes {100 * fin:.0f} % of the CAMS dust mass near the ground ; bin 1 of the boundary run {base:.1f} % of measured PM2.5 ; boundary share if the fine mass is right {A[0]:.1f} / {A[1]:.1f} / {A[2]:.1f} % (bin 1 below the cut: {f_[0]:.2f} / {f_[1]:.2f} / {f_[2]:.2f}) ; if the total mass is right {T_[0]:.1f}-{T_[1]:.1f} % (total of the run itself: {U_[0]:.1f}-{U_[1]:.1f} %) ; height above ground 925 hPa {z[925]:.0f} m, 850 hPa {z[850]:.0f} m")
L.append(f"envelope of the boundary share : {min(env):.1f}-{max(env):.1f} %"); txt = "\n".join(L); print(txt); (B / "synthese/controles/bords_cams.txt").write_text(txt + "\n")
