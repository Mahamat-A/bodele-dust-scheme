"""Diagnostic « la nuit » (règles du 14/12/2026 07h19, PLAN_SUITE.md) : bilan de masse de la poussière dans la boîte Bodélé (d02, horaire).
N1 : M(début), M(fin), flux latéral net sortant F (par côté), émission E, reste R = M0 + E − M1 − F, par classe, nuits 18→06 UTC et jours 06→18 UTC ;
     dépôt attendu par les formules du code : sédimentation (Stokes + Cunningham, rayons et densités de GOCART) + dépôt sec (DRYDEPVEL) × ρ·q du bas.
N2 : part de la masse sous 200 m et au-dessus de la couche limite, à 18, 00 et 06 UTC.
-> synthese/bilan_nuit.csv, bilan_nuit.txt"""
import glob
from pathlib import Path
import numpy as np, pandas as pd, netCDF4

B = Path(__file__).resolve().parents[1]; G = 9.81
FEN = {"F1": ("2020-21_propre", "2021-01-06", "2021-01-19"), "F2": ("2020-21_poussiere", "2021-03-18", "2021-03-31"),
       "F3": ("2021-22_propre", "2021-12-19", "2022-01-01")}
BOX = (16.0, 17.8, 16.5, 19.0)
REFF = np.array([0.73, 1.4, 2.4, 4.5, 8.0]) * 1e-6; DEN = np.array([2500., 2650., 2650., 2650., 2650.])


def vstokes(T, p):
    """vitesse de chute (m/s) par classe, formule du code GOCART (Stokes + Cunningham), T (K), p (Pa)."""
    mu = 1.458e-6 * T ** 1.5 / (T + 110.4); lam = 1.1e-3 / (p / 100) / np.sqrt(T)
    cc = 1 + lam / REFF * (1.257 + 0.4 * np.exp(-1.1 * REFF / lam))
    return 2 / 9 * G * DEN * REFF ** 2 / (mu / cc)


def etat(d, k, sl):
    """masses (t, par classe), flux latéraux sortants (t/s, par classe et côté), dépôt attendu (t/s), N2, émission cumulée (t)."""
    j0, j1, i0, i1 = sl
    mu = (d["MU"][k] + d["MUB"][k]); dnw = -np.asarray(d["DNW"][k]); mf = np.asarray(d["MAPFAC_M"][0]); dx = d.DX
    dpg = dnw[:, None, None] * np.asarray(mu)[None] / G                           # kg d'air sec / m² par couche
    q = np.stack([np.asarray(d[f"DUST_{n}"][k]) for n in range(1, 6)]) * 1e-9      # kg/kg
    area = (dx / mf) ** 2
    M = (q[:, :, j0:j1, i0:i1] * dpg[None, :, j0:j1, i0:i1] * area[None, None, j0:j1, i0:i1]).sum((1, 2, 3)) / 1e3   # t
    U, V = np.asarray(d["U"][k]), np.asarray(d["V"][k])
    fl = {}
    # côtés ouest (i0) et est (i1) : U sur la face, q et masse moyennés entre les deux mailles voisines
    for nom, ii, sgn in (("ouest", i0, -1), ("est", i1, 1)):
        qf = 0.5 * (q[:, :, j0:j1, ii - 1] + q[:, :, j0:j1, ii]); mf_ = 0.5 * (dpg[:, j0:j1, ii - 1] + dpg[:, j0:j1, ii])
        L = dx / mf[j0:j1, ii]
        fl[nom] = sgn * (qf * U[None, :, j0:j1, ii] * mf_[None] * L[None, None]).sum((1, 2)) / 1e3
    for nom, jj, sgn in (("sud", j0, -1), ("nord", j1, 1)):
        qf = 0.5 * (q[:, :, jj - 1, i0:i1] + q[:, :, jj, i0:i1]); mf_ = 0.5 * (dpg[:, jj - 1, i0:i1] + dpg[:, jj, i0:i1])
        L = dx / mf[jj, i0:i1]
        fl[nom] = sgn * (qf * V[None, :, jj, i0:i1] * mf_[None] * L[None, None]).sum((1, 2)) / 1e3
    p = np.asarray(d["P"][k, 0] + d["PB"][k, 0]); T = (np.asarray(d["T"][k, 0]) + 300) * (p / 1e5) ** 0.2857
    rho = p / (287 * T * (1 + 0.61 * np.asarray(d["QVAPOR"][k, 0])))
    c0 = q[:, 0] * rho[None]                                                       # kg/m³ dans la couche du bas
    vs = vstokes(T[j0:j1, i0:i1, None], p[j0:j1, i0:i1, None])                    # (nj, ni, 5) m/s
    vd = np.asarray(d["DRYDEPVEL"][k])[j0:j1, i0:i1]
    dep_sed = (c0[:, j0:j1, i0:i1] * np.moveaxis(vs, -1, 0) * area[None, j0:j1, i0:i1]).sum((1, 2)) / 1e3   # t/s
    dep_sec = (c0[:, j0:j1, i0:i1] * vd[None] * area[None, j0:j1, i0:i1]).sum((1, 2)) / 1e3
    zw = (np.asarray(d["PH"][k]) + np.asarray(d["PHB"][k])) / G; zm = 0.5 * (zw[1:] + zw[:-1]) - np.asarray(d["HGT"][0])[None]
    pbl = np.asarray(d["PBLH"][k])
    mcol = (q.sum(0) * dpg)[:, j0:j1, i0:i1] * area[None, j0:j1, i0:i1]
    bas = mcol[zm[:, j0:j1, i0:i1] < 200].sum() / mcol.sum(); haut = mcol[zm[:, j0:j1, i0:i1] > pbl[None, j0:j1, i0:i1]].sum() / mcol.sum()
    E = float((np.asarray(d["TOT_EDUST"][k])[j0:j1, i0:i1] * area[j0:j1, i0:i1]).sum() / 1e3)            # t cumulées
    return M, fl, dep_sed, dep_sec, bas, haut, E


rows = []
for fn, (nom, deb, fin) in FEN.items():
    run = B / f"runs_maison/{nom}/wrf"; serie = {}
    for f in sorted(glob.glob(str(run / "wrfout_d02_*"))):
        with netCDF4.Dataset(f) as d:
            la, lo = np.asarray(d["XLAT"][0]), np.asarray(d["XLONG"][0])
            m = (la >= BOX[0]) & (la <= BOX[1]) & (lo >= BOX[2]) & (lo <= BOX[3]); jj, ii = np.where(m)
            sl = (max(jj.min(), 3), min(jj.max() + 1, la.shape[0] - 3), max(ii.min(), 3), min(ii.max() + 1, la.shape[1] - 3))   # 3 mailles du bord du d02
            for k, t in enumerate(["".join(x.astype(str)) for x in d["Times"][:]]):
                serie[pd.Timestamp(t.replace("_", " "))] = etat(d, k, sl)
    T = sorted(serie)
    for d0 in pd.date_range(deb, fin):
        for per, h0 in (("jour", 6), ("nuit", 18)):
            a = d0 + pd.Timedelta(hours=h0); b = a + pd.Timedelta(hours=12)
            ts = [t for t in T if a <= t <= b]
            if len(ts) != 13:
                continue
            M0, M1 = serie[a][0], serie[b][0]; E = serie[b][6] - serie[a][6]
            sides = {s: np.trapezoid([serie[t][1][s] for t in ts], dx=3600.0, axis=0) for s in ("ouest", "est", "sud", "nord")}
            F = sum(sides.values())
            sed = np.trapezoid([serie[t][2] for t in ts], dx=3600.0, axis=0); sec = np.trapezoid([serie[t][3] for t in ts], dx=3600.0, axis=0)
            Msum = M0.sum()
            for n in range(5):
                rows.append({"fen": fn, "jour": d0, "periode": per, "classe": n + 1, "M0": M0[n], "M1": M1[n], "F": F[n],
                             **{f"F_{s}": sides[s][n] for s in sides}, "sed_attendu": sed[n], "sec_attendu": sec[n], "E_total": E,
                             "R_sans_E": M0[n] - M1[n] - F[n], "M0_total": Msum})
            rows.append({"fen": fn, "jour": d0, "periode": per, "classe": 0, "E_total": E,
                         "bas_200m_debut": serie[a][4], "haut_pbl_debut": serie[a][5], "bas_200m_milieu": serie[a + pd.Timedelta(hours=6)][4],
                         "haut_pbl_milieu": serie[a + pd.Timedelta(hours=6)][5], "bas_200m_fin": serie[b][4], "haut_pbl_fin": serie[b][5]})
    print(fn, "fait", flush=True)
df = pd.DataFrame(rows)
if df.empty:   # sorties WRF absentes (dépôt sans wrfout) : ne pas écraser la table publiée (audit C-m8, 19/12/2026)
    raise SystemExit("No wrfout_d02 files found: synthese/bilan_nuit.csv left unchanged.")
df.to_csv(B / "synthese/bilan_nuit.csv", index=False)
L = ["Diagnostic « la nuit » — boîte Bodélé (d02), sommes sur les périodes de la fenêtre, en % de la masse présente au début", ""]
for fn in FEN:
    for per in ("nuit", "jour"):
        q = df[(df.fen == fn) & (df.periode == per) & (df.classe > 0)]; z = df[(df.fen == fn) & (df.periode == per) & (df.classe == 0)]
        L.append(f"{fn} {per} ({len(z)} périodes) : émission {z.E_total.sum():.0f} t ; masse au début (somme) {q.M0.sum():.0f} t")
        for n in range(1, 6):
            c = q[q.classe == n]; m0 = c.M0.sum()
            L.append(f"   classe {n} : reste à la fin {100 * c.M1.sum() / m0:5.0f} % | sortie latérale {100 * c.F.sum() / m0:5.0f} % "
                     f"(O {100 * c.F_ouest.sum() / m0:4.0f} E {100 * c.F_est.sum() / m0:4.0f} S {100 * c.F_sud.sum() / m0:4.0f} N {100 * c.F_nord.sum() / m0:4.0f}) | "
                     f"reste du bilan (dépôt + écart, émission comprise) {100 * (c.R_sans_E.sum()) / m0:5.0f} % | dépôt attendu : chute "
                     f"{100 * c.sed_attendu.sum() / m0:4.0f} %, sec {100 * c.sec_attendu.sum() / m0:4.0f} %")
        m0 = q.M0.sum()
        L.append(f"   toutes classes : reste du bilan AVEC émission R = M0 + E − M1 − F = {100 * (m0 + z.E_total.sum() - q.M1.sum() - q.F.sum()) / m0:.0f} % "
                 f"de M0 ; dépôt attendu (chute + sec) {100 * (q.sed_attendu.sum() + q.sec_attendu.sum()) / m0:.0f} %")
        L.append(f"   N2 : sous 200 m {100 * z.bas_200m_debut.mean():.0f} / {100 * z.bas_200m_milieu.mean():.0f} / {100 * z.bas_200m_fin.mean():.0f} % ; "
                 f"au-dessus de la couche limite {100 * z.haut_pbl_debut.mean():.0f} / {100 * z.haut_pbl_milieu.mean():.0f} / {100 * z.haut_pbl_fin.mean():.0f} % "
                 f"(début / milieu / fin)")
    L.append("")
(B / "synthese/bilan_nuit.txt").write_text("\n".join(L) + "\n"); print("\n".join(L))
