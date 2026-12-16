"""Expérience « bords seuls » (règles du 13/12/2026, précisées le 14/12 à 05h21, PLAN_SUITE.md) : jugement de la somme
k × (notre schéma) + (bords et état initial CAMS), par linéarité du traceur passif (aer_ra_feedback = 0).
  combiner_bords.py RUN_MAISON RUN_BORDS NOM DEBUT FIN B0_DOMAINE K_J2 K_J3 K_J2_ECRIT K_J3_ECRIT [K_MASSE]
Mêmes définitions que l'étape 7 :
  critère 9 : PM2.5 aérodynamique = f × ρ·DUST_1 (maille d02 de l'ambassade, 1er niveau), f = 0,57 / 0,72 / 0,97, contre la fourchette observée ;
  critère 4 : AOD poussière WRF (d01, optique de Kok) / AOD MODIS au-dessus de N'Djamena (±0,5°), mêmes passages et pixels, entre 0,5 et 2 ;
             l'AOD de la part « bords » est divisée par B0 (amendement A) ; la valeur non divisée est donnée à côté ;
  critère 6 : corrélation journalière ≥ 0,6 et (après-midi WRF / mesure) / (moyenne WRF / mesure) ≤ 1,5, avec PM2.5 = DUST_1 + 0,286·DUST_2.
Sorties : RUN_BORDS/combinaison_bords.md et .csv
"""
import glob, sys
from pathlib import Path
import numpy as np, pandas as pd, netCDF4

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyse_fenetre as af

B = Path(__file__).resolve().parents[1]; F = (0.57, 0.72, 0.97); ND = (12.1348, 15.0557)
rm, rb, nom, deb, fin = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5]
b0 = float(sys.argv[6]); kj2, kj3, kj2e, kj3e = map(float, sys.argv[7:11]); km = float(sys.argv[11]) if len(sys.argv) > 11 else None
P = (pd.Timestamp(deb, tz="UTC"), pd.Timestamp(fin, tz="UTC") + pd.Timedelta(days=1))


def dust1(run):
    rows = []
    for f in sorted(glob.glob(str(run / "wrfout_d02_*"))):
        with netCDF4.Dataset(f) as d:
            la, lo = d["XLAT"][0], d["XLONG"][0]; j, i = np.unravel_index(((la - ND[0]) ** 2 + (lo - ND[1]) ** 2).argmin(), la.shape)
            for k, t in enumerate(["".join(x.astype(str)) for x in d["Times"][:]]):
                p = d["P"][k, 0, j, i] + d["PB"][k, 0, j, i]; T = (d["T"][k, 0, j, i] + 300) * (p / 1e5) ** 0.2857
                rho = p / (287.0 * T * (1 + 0.61 * d["QVAPOR"][k, 0, j, i]))
                rows.append({"t": pd.Timestamp(t.replace("_", " "), tz="UTC"), "d1": float(d["DUST_1"][k, 0, j, i] * rho)})
    return pd.DataFrame(rows).drop_duplicates("t").set_index("t").d1


s = pd.DataFrame({"m": dust1(rm), "b": dust1(rb)})
s["obs"] = pd.read_csv(rm / f"analyse_{nom}.csv", index_col=0, parse_dates=True).obs_pm25.reindex(s.index)
s = s[(s.index >= P[0]) & (s.index < P[1])].dropna()
lo_ = pd.read_csv(B / "synthese/part_desertique_observee_jours.csv", index_col=0, parse_dates=True)[deb:fin]
hi_ = pd.read_csv(B / "synthese/borne_haute_observee_jours.csv", index_col=0, parse_dates=True)[deb:fin]
o_lo, o_hi = 100 * lo_.desert_large.sum() / lo_.pm.sum(), 100 * hi_.desert_haut.sum() / hi_.pm.sum()

# séries PM2.5 (coupure WRF) pour le critère 6
sm = pd.read_csv(rm / "serie_ndjamena_test_d02.csv", index_col=0, parse_dates=True).pm25_poussiere
sb = pd.read_csv(rb / "serie_ndjamena_test_d02.csv", index_col=0, parse_dates=True).pm25_poussiere
h = pd.DataFrame({"m": sm, "b": sb}); h["obs"] = s.obs.reindex(h.index)
h = h[(h.index >= P[0]) & (h.index < P[1])].dropna()
loc = h.index.tz_convert("Africa/Ndjamena").hour

# MODIS au-dessus de N'Djamena (mêmes passages, mêmes pixels)
jours = pd.date_range(deb, fin, freq="D")
mm, mb = af.modis(rm, jours), af.modis(rb, jours)
mm, mb = mm[mm.zone == "ndjamena"].set_index("t"), mb[mb.zone == "ndjamena"].set_index("t")
commun = mm.index.intersection(mb.index)
assert np.allclose(mm.loc[commun, "modis"], mb.loc[commun, "modis"]), "passages MODIS différents"
mm, mb = mm.loc[commun], mb.loc[commun]

cas = [("J0 bords seuls", 0.0), ("Maison seule (C tel quel)", None), ("J1 C tel quel", 1.0), (f"J2 C ×{kj2:g} (recalculé)", kj2),
       (f"J2 C ×{kj2e:g} (écrit)", kj2e), (f"J3 C ×{kj3:g} (recalculé)", kj3), (f"J3 C ×{kj3e:g} (écrit)", kj3e)]
if km:
    cas.append((f"Info : C ×{km:g} (bilan net seul, masse)", km))
L = [f"# « Bords seuls » + notre schéma — {nom} ({deb} → {fin})", "",
     f"Fourchette observée (critère 9) : **{o_lo:.0f} – {o_hi:.0f} %** ({len(lo_)} jours) ; {len(s)} heures ; {len(commun)} passages MODIS ; "
     f"AOD MODIS moyenne {mm.modis.mean():.3f} ; B0 = ×{b0:g}", "",
     "| Cas | Critère 9 : part désertique bas / central / haut | C9 | Part des bords | C4 : colonne / MODIS (non divisée) | C4 | "
     "C6 : r journalier ; après-midi | C6 |", "|---|---|---|---|---|---|---|---|"]
rows = []
for lab, k in cas:
    bw = 0.0 if k is None else 1.0; k = 1.0 if k is None else k
    d1 = k * s.m + bw * s.b
    w = [100 * f * d1.sum() / s.obs.sum() for f in F]
    ok9 = w[2] >= o_lo and w[0] <= o_hi
    part = 100 * bw * s.b.sum() / d1.sum()
    a = (k * mm.wrf + bw * mb.wrf / b0).mean() / mm.modis.mean(); a_nd = (k * mm.wrf + bw * mb.wrf).mean() / mm.modis.mean()
    ok4 = 0.5 <= a <= 2
    p = k * h.m + bw * h.b; jr = pd.concat([p, h.obs], axis=1).resample("D").mean()
    rj = float(jr.iloc[:, 0].corr(jr.iloc[:, 1]))
    am = (p[(loc >= 13) & (loc < 18)].mean() / h.obs[(loc >= 13) & (loc < 18)].mean()) / (p.mean() / h.obs.mean())
    ok6 = rj >= 0.6 and am <= 1.5
    L.append(f"| {lab} | {w[0]:.0f} / {w[1]:.0f} / {w[2]:.0f} % | {'RÉUSSI' if ok9 else 'échec'} | {part:.0f} % | ×{a:.2f} (×{a_nd:.2f}) | "
             f"{'RÉUSSI' if ok4 else 'échec'} | {rj:.2f} ; {am:.2f} | {'RÉUSSI' if ok6 else 'échec'} |")
    rows.append({"cas": lab, "k": k, "bords": bw, "c9_bas": w[0], "c9_central": w[1], "c9_haut": w[2], "c9": ok9, "part_bords_%": part,
                 "c4": a, "c4_non_divise": a_nd, "c4_ok": ok4, "r_journalier": rj, "apresmidi": am, "c6": ok6})
# facteur sur C qu'il faudrait pour que la part centrale atteigne la borne basse observée (information, pas un calage)
need = (o_lo / 100 * s.obs.sum() / F[1] - s.b.sum()) / s.m.sum()
L += ["", f"Information (pas un calage) : avec les bords, il faudrait C × {need:.0f} pour que la valeur CENTRALE atteigne la borne basse "
          f"observée ({o_lo:.0f} %) ; avec la variante haute (f = 0,97) : C × {(o_lo / 100 * s.obs.sum() / F[2] - s.b.sum()) / s.m.sum():.0f}."]
(rb / "combinaison_bords.md").write_text("\n".join(L) + "\n"); pd.DataFrame(rows).to_csv(rb / "combinaison_bords.csv", index=False)
pd.DataFrame({"maison": s.m, "bords": s.b, "obs": s.obs}).to_csv(rb / "combinaison_bords_horaire.csv")
print("\n".join(L))
