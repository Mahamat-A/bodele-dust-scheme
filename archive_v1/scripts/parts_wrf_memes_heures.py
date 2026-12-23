"""Part désertique simulée (WRF-Chem) et observée sur EXACTEMENT les mêmes heures, heures de tempête comprises (audit C-I4, 19/12/2026).
combinaison_bords_horaire.csv ne garde que les heures qc = 0 : depuis que la fourchette observée garde les heures marquées en tempête (règle
« tempete » de fourchette_observee_v2.py), la part WRF et la fourchette ne portaient plus sur les mêmes heures en F2.
Ici : PM2.5 désertique WRF = f × ρ·DUST_1 (maille d02 de l'ambassade, 1er niveau ; f = 0,57 / 0,72 / 0,97), comme combiner_bords.py ;
observation = BAM de donnees/ambassade_pm25_finale.csv avec la même règle que la fourchette (qc = 0, plus heures saturées / pics / invalides
officielles si METAR ou SYNOP ±1 h ≤ 5 km ; saturées à 985) ; mêmes heures pour les deux. Modes : toutes heures / jours valides de la fourchette S6.
Sortie : synthese/parts_wrf_memes_heures.txt
Not in the repository: the WRF-Chem outputs (wrfout_d02, tens of GB) and the hourly series of the runs; synthese/parts_wrf_memes_heures.txt is the deposited result."""
import glob
from pathlib import Path
import numpy as np, pandas as pd, netCDF4

B = Path(__file__).resolve().parents[1]; F = (0.57, 0.72, 0.97); ND = (12.1348, 15.0557)
W = {"F1": ("2020-21_propre", "2021-01-06", "2021-01-19"), "F2": ("2020-21_poussiere", "2021-03-18", "2021-03-31"),
     "F3": ("2021-22_propre", "2021-12-19", "2022-01-01")}
CAS = [("bords seuls (sans émission)", 0.0), ("+ bords, C tel quel", 1.0), ("+ bords, C × 9,8", 9.8)]

def dust1(run):
    rows = []
    for f in sorted(glob.glob(str(run / "wrfout_d02_*"))):
        with netCDF4.Dataset(f) as d:
            la, lo = d["XLAT"][0], d["XLONG"][0]; j, i = np.unravel_index(((la - ND[0]) ** 2 + (lo - ND[1]) ** 2).argmin(), la.shape)
            for k, t in enumerate(["".join(x.astype(str)) for x in d["Times"][:]]):
                p = d["P"][k, 0, j, i] + d["PB"][k, 0, j, i]; T = (d["T"][k, 0, j, i] + 300) * (p / 1e5) ** 0.2857
                rho = p / (287.0 * T * (1 + 0.61 * d["QVAPOR"][k, 0, j, i]))
                rows.append({"t": pd.Timestamp(t.replace("_", " ")), "d1": float(d["DUST_1"][k, 0, j, i] * rho)})
    return pd.DataFrame(rows).drop_duplicates("t").set_index("t").d1

# observation horaire, règle « tempete » (identique à fourchette_observee_v2.py)
a = pd.read_csv(B / "donnees/ambassade_pm25_finale.csv", index_col=0, parse_dates=True); a = a[~a.index.duplicated()]
m = pd.concat([pd.read_csv(f, low_memory=False, usecols=lambda c: c in ("DATE", "VIS")) for f in sorted((B / "donnees/isd/ndjamena_complet").glob("20*.csv"))])
v = pd.to_numeric(m.VIS.astype(str).str.split(",").str[0], errors="coerce") / 1000
vis = pd.Series(v.values, index=pd.to_datetime(m.DATE)).sort_index(); vis = vis[vis < 999]
tt = a.index.tz_convert(None); sat = ((a.qc & 1) > 0).values
garde = np.array([bool(x) and bool((vis[t - pd.Timedelta(hours=1):t + pd.Timedelta(hours=1)] <= 5).any()) for x, t in zip(((a.qc & 13) > 0).values, tt)])
a.loc[sat & garde, "pm25"] = 985.0
obs = a[(a.qc == 0).values | garde].pm25; obs.index = obs.index.tz_convert(None)
obs0 = a[(a.qc == 0).values].pm25; obs0.index = obs0.index.tz_convert(None)      # heures qc = 0 seules (méthode de la v1.0.0, contrôle)
J = pd.read_csv(B / "synthese/fourchette_v2_jours_S6.csv", index_col=0, parse_dates=True)

L = ["Part désertique WRF et observée sur les mêmes heures (heures de tempête comprises) — f = 0,57 / 0,72 / 0,97", ""]
for n, (w, deb, fin) in W.items():
    s = pd.DataFrame({"m": dust1(B / "runs_maison" / w / "wrf"), "b": dust1(B / "runs_bords" / w / "wrf"), "afwa": dust1(B / "runs_v2" / w / "wrf")})
    s["obs0"] = obs0.reindex(s.index); s["obs"] = obs.reindex(s.index); s = s[deb:fin]; extra = []
    for lab, col in (("notre schéma seul (C tel quel)", "m"), ("AFWA (montage de la v1.0.0)", "afwa")):
        x0 = s.dropna(subset=["obs0"]); x1 = s.dropna(subset=["obs"])
        extra.append(f"  {lab:32s} heures qc = 0 : " + " / ".join(f"{100 * f * x0[col].sum() / x0.obs0.sum():.1f}" for f in F)
                 + " %  |  mêmes heures que la fourchette : " + " / ".join(f"{100 * f * x1[col].sum() / x1.obs.sum():.1f}" for f in F) + " %")
    sp = pd.read_csv(B / "runs_maison" / w / "wrf" / "serie_ndjamena_test_d02.csv", index_col=0, parse_dates=True).pm25_poussiere
    sp.index = sp.index.tz_convert(None) if sp.index.tz is not None else sp.index
    for lab_o, o_ in (("qc = 0", obs0), ("mêmes heures que la fourchette", obs)):
        q = pd.concat([sp, o_], axis=1, keys=["w", "o"])[deb:fin].dropna().resample("D").mean().dropna()
        extra.append(f"  corrélation journalière notre schéma / mesure (définition d'analyse_fenetre.py), heures {lab_o} : {q.w.corr(q.o):.2f}")
    j28 = s.loc["2021-03-28"].dropna(subset=["obs"]) if n == "F2" else None
    if j28 is not None: extra.append(f"  28/03/2021 ({len(j28)} h) : C × 9,8 + bords, f = 0,72 : {0.72 * (9.8 * j28.m + j28.b).mean():.0f} µg/m³ ; observé (PM2.5 total) {j28.obs.mean():.0f}")
    s = s.drop(columns=["obs0"]).dropna(subset=["m", "b", "obs"])
    g = J[deb:fin]; lo, hi = 100 * g.desert_bas.sum() / g.pm.sum(), 100 * g.desert_haut.sum() / g.pm_local.sum()
    n985 = int((s.obs >= 985).sum())
    L.append(f"=== {n} ({deb} → {fin}) : fourchette observée S6 {lo:.0f}–{hi:.0f} % ; {len(s)} heures appariées, dont {n985} à 985 µg/m³"); L += extra
    for mode in ("toutes heures", "jours valides"):
        x = s if mode == "toutes heures" else s[s.index.normalize().isin(g.index)]
        for lab, k in CAS:
            d = k * x.m + x.b; w_ = [100 * f * d.sum() / x.obs.sum() for f in F]
            ok = "RÉUSSI" if (w_[2] >= lo and w_[0] <= hi) else "échec"
            L.append(f"  [{mode:13s}] {lab:28s} {w_[0]:5.1f} / {w_[1]:5.1f} / {w_[2]:5.1f} %  → {ok}")
txt = "\n".join(L); print(txt); (B / "synthese/parts_wrf_memes_heures.txt").write_text(txt + "\n")
