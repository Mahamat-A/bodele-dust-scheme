"""Rules M1 to M4 written on 11/12/2026 for "does our scheme do better than AFWA inside WRF-Chem?", put in one table (22/12/2026, after the independent review of version 2.0.0).
M1: contrasts Bodele / Kanem and Bodele / north of Faya closer to MODIS than AFWA in at least 2 windows of 3. The second contrast had never been computed.
M2: column over N'Djamena closer to MODIS than AFWA in F1 and F3. M3: desert-share test (parts_wrf_v3.py). M4: daily correlation not lower than AFWA by more than 0.05 in F2 and F3.
Closeness: |ln(model / MODIS)|, same passes and pixels (mean maps, pixels with at least 3 passes, as in batterie_evaluation.py). Also: how much too low the dust column is over the source.
Also: fall of the column from Bodele to N'Djamena (batterie.json, criterion 3 of the PM2.5 report), and dust seen by CALIPSO over the source (verif_calipso.txt, where the model is C x 9.8).
Output: synthese/controles/regles_wrf.txt. Not in the repository: aod_poussiere_d01.nc and batterie.json (WRF output), MODIS images."""
import json, re, sys
from pathlib import Path
import numpy as np, pandas as pd, netCDF4
from scipy.interpolate import RegularGridInterpolator
B = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(B / "scripts")); import modis_gibs as mg
F = {"F1": ("2020-21_propre", "2021-01-06", "2021-01-19"), "F2": ("2020-21_poussiere", "2021-03-18", "2021-03-31"), "F3": ("2021-22_propre", "2021-12-19", "2022-01-01")}
Z = {"Bodele (16-17.8N 16.5-19E)": (16, 17.8, 16.5, 19), "Bodele area (15.5-18N 14.5-19.5E)": (15.5, 18, 14.5, 19.5), "Kanem (13-16N 14-18E)": (13, 16, 14, 18), "north of Faya (17.8-20N 17-21E)": (17.8, 20, 17, 21), "N'Djamena (11.6-12.6N 14.5-15.5E)": (11.6, 12.6, 14.5, 15.5)}
b0, k0, f0, n0 = [list(Z)[i] for i in (0, 2, 3, 4)]; RUN = {"our scheme": "runs_maison", "AFWA": "runs_v2"}; tab = mg.table(); L = []; V = {}
for w, (dos, a, b) in F.items():
    A = {}
    for r, d in RUN.items():
        with netCDF4.Dataset(B / d / dos / "wrf/aod_poussiere_d01.nc") as x: A[r] = (pd.to_datetime(x["temps"][:], unit="h", origin="2000-01-01"), np.asarray(x["aod_poussiere_550"][:]), x["lat"][:, 0], x["lon"][0, :])
    s = n = None
    for j in pd.date_range(a, b):
        for sat, h in (("Terra", 9), ("Aqua", 12)):
            p = mg.DOS / f"{sat}_DB_{j:%Y-%m-%d}.png"; ts = j + pd.Timedelta(hours=h)
            if not p.exists() or any(ts not in A[r][0] for r in A): continue
            mo, la, lo, *_ = mg.lire(p, tab); G = np.meshgrid(la, lo, indexing="ij")
            q = [np.asarray(mo, float)] + [RegularGridInterpolator((A[r][2], A[r][3]), A[r][1][A[r][0].get_loc(ts)], bounds_error=False)(tuple(G)) for r in A]
            ok = np.all(np.isfinite(q), 0); s = np.zeros((3,) + mo.shape) if s is None else s; n = np.zeros(mo.shape) if n is None else n; s[:, ok] += np.array(q)[:, ok]; n[ok] += 1
    m = np.where(n >= 3, s / np.maximum(n, 1), np.nan); LA, LO = G
    v = {z: np.nanmean(m[:, (LA >= c[0]) & (LA <= c[1]) & (LO >= c[2]) & (LO <= c[3])], 1) for z, c in Z.items()}; V[w] = v; L.append(f"{w}: dust or aerosol column, MODIS / our scheme / AFWA")
    for z, x in v.items(): L.append(f"   {z:36s} {x[0]:.3f} / {x[1]:.4f} / {x[2]:.3f} ; MODIS divided by our scheme {x[0] / x[1]:.0f} ; by AFWA {x[0] / x[2]:.1f}")
    for nom, z in (("Kanem", k0), ("north of Faya", f0)):
        c = v[b0] / v[z]; e = np.abs(np.log(c[1:] / c[0])); L.append(f"   contrast Bodele / {nom:14s} MODIS {c[0]:.2f} ; our scheme {c[1]:.2f} ; AFWA {c[2]:.2f} -> closer: {'our scheme' if e[0] < e[1] else 'AFWA'}"); v[nom] = e[0] < e[1]
    x = v[n0]; e = np.abs(np.log(x[1:] / x[0])); v["M2"] = e[0] < e[1]
L += ["", f"M1 Bodele / Kanem: our scheme closer in {sum(bool(V[w]['Kanem']) for w in F)} of 3 ; Bodele / north of Faya: closer in {sum(bool(V[w]['north of Faya']) for w in F)} of 3 (rule: at least 2 of 3)",
      f"M2 column over N'Djamena closer to MODIS than AFWA: F1 {bool(V['F1']['M2'])}, F2 {bool(V['F2']['M2'])}, F3 {bool(V['F3']['M2'])} (rule: F1 and F3)"]
D = {"our scheme": "scheme", "AFWA": "afwa"}; P = (B / "synthese/parts_wrf_v3.txt").read_text().split("\n"); g = [l for i, l in enumerate(P) if "daily correlation" in l]; h = [l for l in P if l[:2] in ("F1", "F2", "F3")]
L.append("M4 daily correlation (parts_wrf_v3.txt, same hours):"); L += ["   " + a[:2] + " " + b.split(":", 1)[1].strip()[:140] for a, b in zip(h, g) if "same hours" in a]
L.append("Fall of the column from Bodele to N'Djamena (Bodele divided by N'Djamena), MODIS / our scheme / AFWA ; criterion: at least half of MODIS")
for w, (dos, a, b) in F.items():
    g_ = {r: json.loads((B / d / dos / "wrf/batterie.json").read_text())["valeurs"] for r, d in RUN.items()}; o, z = g_["our scheme"], g_["AFWA"]
    L.append(f"   {w} {o['gradient_modis']:.1f} / {o['gradient_wrf']:.1f} / {z['gradient_wrf']:.1f} -> our scheme {'passes' if o['gradient_wrf'] >= o['gradient_modis'] / 2 else 'fails'}, AFWA {'passes' if z['gradient_wrf'] >= o['gradient_modis'] / 2 else 'fails'}")
L.append("Dust optical depth over the source by day, CALIPSO divided by our scheme (C as calibrated = C x 9.8 profile / 9.8 ; in F3 the profile also holds the boundary dust)"); K = (B / "synthese/verif_calipso.txt").read_text()
for w in F: c, m = [float(re.search(rf"^{w} nord .*?jour {n_} .*?([0-9.]+)$", K, re.M).group(1)) for n_ in ("CALIOP", "WRF")]; L.append(f"   {w} {c:.3f} / {m / 9.8:.4f} = {c / m * 9.8:.0f}")
txt = "\n".join(L); print(txt); (B / "synthese/controles/regles_wrf.txt").write_text(txt + "\n")
