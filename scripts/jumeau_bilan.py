"""Test du jumeau (12/12/2026, règles écrites AVANT dans PLAN_SUITE.md) : la méthode de bilan de l'étape 5 retrouve-t-elle le C
connu de WRF ? On applique le même bilan net sortant (boîte du complexe de Bodélé) aux sorties de WRF où l'émission vraie est connue.
  jumeau_bilan.py DOSSIER_RUN DEBUT FIN   ->  DOSSIER_RUN/jumeau_bilan.txt / .csv
Projection Mercator (MAP_PROJ = 3) : vents de grille = vents géographiques, latitudes et longitudes séparables.
"""
import glob, re, sys
from pathlib import Path
import numpy as np, pandas as pd, netCDF4
B = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(B / "scripts")); import appliquer_erod_maison as am

run, D0, D1 = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
BOX = (15.5, 18.0, 14.5, 19.5); R_T = 6371e3; UT = 9.9; MEE = 0.6
C_VRAI = float(re.search(r"dust_alpha\s*=\s*([\d.eE+-]+)", (run / "namelist.input").read_text()).group(1)) * 1e-11
NIV = (92500.0, 85000.0, 70000.0)

with netCDF4.Dataset(run / "aod_poussiere_d01.nc") as d:
    TA = pd.to_datetime(np.asarray(d["temps"][:]), unit="h", origin="2000-01-01"); AOD = np.asarray(d["aod_poussiere_550"][:])


def interp_p(x, p, niv):
    """x, p : (k, j, i) ; valeur de x au niveau de pression niv (interpolation linéaire en ln p), colonne par colonne."""
    lp = np.log(p); ln = np.log(niv); out = np.full(p.shape[1:], np.nan)
    for k in range(p.shape[0] - 1):
        m = (lp[k] >= ln) & (lp[k + 1] < ln) & np.isnan(out)
        w = (lp[k][m] - ln) / (lp[k][m] - lp[k + 1][m]); out[m] = x[k][m] + w * (x[k + 1][m] - x[k][m])
    return out


rows = []
for f in sorted(glob.glob(str(run / "wrfout_d01_*"))):
    with netCDF4.Dataset(f) as d:
        tt = pd.to_datetime(["".join(x.astype(str)) for x in np.asarray(d["Times"][:])], format="%Y-%m-%d_%H:%M:%S")
        la, lo = np.asarray(d["XLAT"][0]), np.asarray(d["XLONG"][0]); lat1, lon1 = la[:, 0], lo[0, :]
        S = am.s_wrf(la, lo); aire = (d.DX / np.asarray(d["MAPFAC_M"][0])) ** 2 if "MAPFAC_M" in d.variables else (d.DX * np.cos(np.radians(la)) / np.cos(np.radians(12.0))) ** 2
        cx = (la >= BOX[0]) & (la <= BOX[1]) & (lo >= BOX[2]) & (lo <= BOX[3])
        for k, t in enumerate(tt):
            if not (pd.Timestamp(D0) <= t < pd.Timestamp(D1) + pd.Timedelta(days=1)) or t not in TA:
                continue
            p = np.asarray(d["P"][k]) + np.asarray(d["PB"][k])
            u = 0.5 * (np.asarray(d["U"][k])[:, :, 1:] + np.asarray(d["U"][k])[:, :, :-1])
            v = 0.5 * (np.asarray(d["V"][k])[:, 1:, :] + np.asarray(d["V"][k])[:, :-1, :])
            U = np.nanmean([interp_p(u, p, n) for n in NIV], axis=0); V = np.nanmean([interp_p(v, p, n) for n in NIV], axis=0)
            # masse vraie de la colonne (kg/m²) : Σ DUST_n (µg/kg) × ρ × Δz × 1e-9
            ph = (np.asarray(d["PH"][k]) + np.asarray(d["PHB"][k])) / 9.81; dz = np.diff(ph, axis=0)
            T = (np.asarray(d["T"][k]) + 300.0) * (p / 1e5) ** 0.2857; rho = p / (287.0 * T * (1 + 0.61 * np.asarray(d["QVAPOR"][k])))
            mcol = sum(np.asarray(d[f"DUST_{n}"][k]) for n in range(1, 6)) * rho * dz * 1e-9
            mcol = mcol.sum(0)
            aod = AOD[TA.get_loc(t)]
            u10 = np.hypot(np.asarray(d["U10"][k]), np.asarray(d["V10"][k])); sm = np.asarray(d["SMOIS"][k, 0])
            q = np.where((u10 > UT) & (sm <= 0.10), u10 ** 3 * (1 + UT / np.maximum(u10, 1e-6)) * (1 - (UT / np.maximum(u10, 1e-6)) ** 2), 0.0)
            E = float((S * q * aire)[cx & (np.asarray(d["LANDMASK"][k]) > 0.5)].sum())          # émission vraie = C_VRAI × E (kg/s)
            flux = {"aod": 0.0, "masse": 0.0}
            for bord in ("N", "S", "E", "O"):
                if bord in ("N", "S"):
                    i = np.abs(lat1 - (BOX[1] if bord == "N" else BOX[0])).argmin(); j = np.where((lon1 >= BOX[2]) & (lon1 <= BOX[3]))[0]
                    idx = (np.full(j.size, i), j); dl = R_T * np.radians(np.abs(np.gradient(lon1)))[j] * np.cos(np.radians(lat1[i]))
                    vn = V[idx] * (1 if bord == "N" else -1)
                else:
                    j = np.abs(lon1 - (BOX[3] if bord == "E" else BOX[2])).argmin(); i = np.where((lat1 >= BOX[0]) & (lat1 <= BOX[1]))[0]
                    idx = (i, np.full(i.size, j)); dl = R_T * np.radians(np.abs(np.gradient(lat1)))[i]
                    vn = U[idx] * (1 if bord == "E" else -1)
                flux["aod"] += float(np.nansum(aod[idx] / (MEE * 1000.0) * vn * dl))
                flux["masse"] += float(np.nansum(mcol[idx] * vn * dl))
            em = float(np.nansum(aod[cx]) / max(np.nansum(mcol[cx]) * 1000.0, 1e-12))       # MEE effective dans la boîte (m²/g)
            rows.append({"t": t, "E": E, "vrai": C_VRAI * E, "F_aod": flux["aod"], "F_masse": flux["masse"], "mee_boite": em})
D = pd.DataFrame(rows).set_index("t"); D.to_csv(run / "jumeau_bilan.csv")


def pente(x, y):
    m = x > 0
    return float((x[m] * y[m]).sum() / (x[m] ** 2).sum()) if m.sum() else np.nan


L = [f"Test du jumeau (jumeau_bilan.py) — {run} — {D0} → {D1} — C_vrai = {C_VRAI:.3g}"]
for nom, sel in (("09 et 12 UTC (comme MODIS)", D.index.hour.isin([9, 12])), ("toutes les sorties de 3 h", np.ones(len(D), bool))):
    d = D[sel]; ca, cm = pente(d.E.values, d.F_aod.values), pente(d.E.values, d.F_masse.values)
    L.append(f"[{nom}] {len(d)} instants, {(d.E > 0).sum()} avec émission : C_apparent (AOD/0,6) {ca:.3g} → R = {ca / C_VRAI:.3f} ; "
             f"C_apparent (masse vraie) {cm:.3g} → R_masse = {cm / C_VRAI:.3f} ; corrélation flux/émission {np.corrcoef(d.E, d.F_aod)[0, 1]:+.2f}")
r = pente(D[D.index.hour.isin([9, 12])].E.values, D[D.index.hour.isin([9, 12])].F_aod.values) / C_VRAI
L.append(f"MEE effective dans la boîte : médiane {D.mee_boite.median():.2f} m²/g (méthode : 0,6)")
L.append(f"Émission vraie du complexe : {D.vrai.mean() * 86400 / 1e9:.3f} Tg/j en moyenne ; flux net sortant (masse vraie) {D.F_masse.mean() * 86400 / 1e9:+.3f} Tg/j")
L.append(f"J1 (règle) : R = {r:.3f} → " + (f"la méthode sous-estime d'un facteur {1 / r:.1f} ; C corrigé candidat = 2,74e-11 / R = {2.74e-11 / r:.3g}" if r <= 0.5 else "pas de sous-estimation importante"))
print("\n".join(L)); (run / "jumeau_bilan.txt").write_text("\n".join(L) + "\n")
