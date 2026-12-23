"""Figure 14 (and 14b, 14c): boundary experiment, day by day, with version 3 of the observed range (22/12/2026).
  figure_bords_v3.py F1|F2|F3  ->  synthese/fig_bords_v3_<F>.png
a) and b): synthese/parts_wrf_v3_jours.csv, poussiere_wrf_horaire.csv and fourchette_v3_jours.csv. c): dust column of the model against MODIS at N'Djamena
(box of 0.5 degree), synthese/colonne_ndjamena.csv ; if this file is absent it is remade from the model AODs and the MODIS images (not in the repository).
Boundary AOD divided by B0 (1.35 / 1.11 / 1.28: difference between the optics of CAMS and of WRF, measured with controle_b0_cams.py)."""
import sys
from pathlib import Path
import numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
B = Path(__file__).resolve().parents[1]; S = B / "synthese"; sys.path.insert(0, str(B / "scripts")); import fourchette_observee_v3 as f3
P = {"F1": ("2020-21_propre", "2021-01-06", "2021-01-19", 1.35, "6–19 January 2021", 9.8), "F2": ("2020-21_poussiere", "2021-03-18", "2021-03-31", 1.11, "18–31 March 2021", 6.8),
     "F3": ("2021-22_propre", "2021-12-19", "2022-01-01", 1.28, "19 December 2021 – 1 January 2022", 14.3)}
fic = S / "colonne_ndjamena.csv"
if not fic.exists():
    import analyse_fenetre as af
    X = []
    for n, (nom, a, b, *_) in P.items():
        j = pd.date_range(a, b, freq="D"); m, w = [z[z.zone == "ndjamena"].set_index("t") for z in (af.modis(B / f"runs_maison/{nom}/wrf", j), af.modis(B / f"runs_bords/{nom}/wrf", j))]
        X.append(pd.DataFrame({"window": n, "modis": m.modis, "scheme": m.wrf, "boundaries": w.wrf.reindex(m.index)}))
    pd.concat(X).round(4).to_csv(fic, index_label="utc")
FEN = sys.argv[1]; nom, DEB, FIN, B0, txt, TW = P[FEN]; F = (0.57, 0.72, 0.86); OR, BL, GR, K = "#d4531a", "#1f4e79", "#a8a8a8", "#222222"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
J = pd.read_csv(S / "parts_wrf_v3_jours.csv", index_col=0, parse_dates=True); J = J[J.window == FEN]; C = pd.read_csv(fic, index_col=0, parse_dates=True); C = C[C.window == FEN]
d = f3.jours(); lo_, hi_ = f3.basse(d, f3.indice(9, 16))[2], f3.haute(d, f3.clair(6, 18, 6))[2]; r = lambda dd, l, h: (100 * l[DEB:FIN].sum() / dd.pm[DEB:FIN].sum(), 100 * h[DEB:FIN].sum() / dd.pm[DEB:FIN].sum()); lo, hi = r(d, lo_, hi_)
fig, ax = plt.subplots(3, 1, figsize=(11, 12), gridspec_kw={"height_ratios": [1.15, 0.8, 0.9]}); a = ax[0]; x = np.arange(len(J)); w = 0.38
a.bar(x - w / 2, J.pm25, w, color="#dcdcdc", label="measured PM2.5, total (US Embassy)"); a.vlines(x - w / 2, J.low, J.high, color=K, lw=3, label="observed desert dust, between the two limits")
z = J["dust"].astype(str).eq("True"); a.plot((x - w / 2)[z], J.pm25[z] + 0.02 * J.pm25.max(), "v", color=K, ms=5, label="day with dust seen at midday")
a.bar(x + w / 2, J["scheme_x9.8"], w, color=OR, label="model: our scheme, C × 9.8"); a.bar(x + w / 2, J.boundaries, w, bottom=J["scheme_x9.8"], color=BL, label="model: dust from the boundaries (CAMS)")
a.set_xticks(x, [f"{t:%d/%m}" for t in J.index], fontsize=9); a.set(ylabel="daily mean (µg/m³)", title=f"a) {FEN}, {txt}: PM2.5 and desert dust"); a.legend(frameon=False, fontsize=9, loc="upper left" if FEN == "F2" else "upper right")
M = pd.read_csv(S / "poussiere_wrf_horaire.csv", index_col=0, parse_dates=True); M = M[M.window == FEN]; ok = (f3.a0.qc == 0).values | f3.conf; o = f3.a0.pm25[ok].clip(upper=985); H = M.join(o[~o.index.duplicated()].rename("obs"), how="inner").dropna(subset=["obs"])
a = ax[1]; a.axvspan(lo, hi, color="#f7d9c4", lw=0, label=f"observed range: {lo:.0f}–{hi:.0f} %")
if FEN == "F2":
    dq = f3.jours(False); l2, h2 = r(dq, f3.basse(dq, f3.indice(9, 16))[2], f3.haute(dq, f3.clair(6, 18, 6))[2]); a.axvspan(l2, h2, facecolor="none", edgecolor="#b98a63", ls="--", lw=1.2, label=f"without the flagged storm hours: {l2:.0f}–{h2:.0f} %")
CAS = [("boundaries only, no emission", 0, 1), ("our scheme only, C as calibrated", 1, 0), ("boundaries + our scheme, C as calibrated", 1, 1), (f"boundaries + our scheme, C × {TW:g} (factor of this window)", TW, 1), ("boundaries + our scheme, C × 9.8 (common factor)", 9.8, 1)]
if TW == 9.8: CAS = CAS[:3] + CAS[4:]
for i, (n, k, bw) in enumerate(CAS):
    v = [100 * f * (k * H.scheme_d1 + bw * H.boundaries_d1).sum() / H.obs.sum() for f in F]; c = OR if v[2] >= lo and v[0] <= hi else GR
    a.plot([v[0], v[2]], [i, i], color=c, lw=6, solid_capstyle="butt"); a.plot(v[1], i, "o", color="white", mec=c, ms=7); a.text(v[2] + 1.2, i, (f"{v[0]:.0f}–{v[2]:.0f} %" if v[2] >= 3 else f"{v[0]:.1f}–{v[2]:.1f} %"), va="center", fontsize=9)
a.set_yticks(range(len(CAS)), [c[0] for c in CAS], fontsize=9); a.set_ylim(len(CAS) - 0.4, -0.6); a.set(xlim=(0, 100), xlabel="desert share of measured PM2.5 (%)", title="b) Desert share: orange = overlaps the observed range, grey = does not"); a.legend(frameon=False, fontsize=9, loc="lower right")
a = ax[2]; x = np.arange(len(C)); a.bar(x, 9.8 * C.scheme, 0.6, color=OR, label="model: our scheme, C × 9.8"); a.bar(x, C.boundaries / B0, 0.6, bottom=9.8 * C.scheme, color=BL, label="model: dust from the boundaries"); a.plot(x, C.modis, "D", color=K, ms=5, label="MODIS, all aerosols")
rap = (9.8 * C.scheme + C.boundaries / B0).mean() / C.modis.mean(); a.set_xticks(x, [f"{t:%d/%m} {t:%H}h" for t in C.index], fontsize=8, rotation=60, ha="right", rotation_mode="anchor"); a.set(ylabel="aerosol optical depth, 550 nm", title=f"c) Column over N'Djamena at the MODIS passes (UTC): model / MODIS = {rap:.2f}"); a.legend(frameon=False, fontsize=9, loc="upper right" if FEN != "F2" else "upper left")
fig.tight_layout(); fig.savefig(S / f"fig_bords_v3_{FEN}.png", dpi=130); print(FEN, f"observed {lo:.1f}-{hi:.1f} ; column ratio {rap:.3f} ; {len(C)} passes")
