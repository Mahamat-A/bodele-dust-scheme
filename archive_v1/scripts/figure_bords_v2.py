"""Figures de l'expérience « bords seuls » avec la fourchette observée v2 (15/12/2026) — remplacent pour le rapport fig_bords_seuls_F*.png (v1, gardées).
Seule l'observation change : bornes journalières et fourchette de la fenêtre lues dans fourchette_v2_jours_S6.csv (principale) ; la variante
« temps présent des METAR seuls, S = 7 » est montrée en hachuré. Les parts WRF sont celles de combinaison_bords.csv (inchangées) ; le verdict du
critère 9 est recalculé contre la fourchette v2 (recoupement des fourchettes, règle du 08/12).
  figure_bords_v2.py F1|F2|F3  ->  synthese/fig_bords_seuls_<F>_v2.png
"""
import sys
from pathlib import Path
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyse_fenetre as af

B = Path(__file__).resolve().parents[1]; FEN = sys.argv[1]
P = {"F1": ("2020-21_propre", "2021-01-06", "2021-01-19", 1.35, "06/01 – 19/01/2021"),
     "F2": ("2020-21_poussiere", "2021-03-18", "2021-03-31", 1.11, "18/03 – 31/03/2021"),
     "F3": ("2021-22_propre", "2021-12-19", "2022-01-01", 1.28, "19/12/2021 – 01/01/2022")}
nom, DEB, FIN, B0, txt = P[FEN]; K, FC = 9.8, 0.72
RB, RM = B / f"runs_bords/{nom}/wrf", B / f"runs_maison/{nom}/wrf"
OR, BL, GR, K_ = "#c0622b", "#1f5fa8", "#9a9a9a", "#222222"
h = pd.read_csv(RB / "combinaison_bords_horaire.csv", index_col=0, parse_dates=True)
c = pd.read_csv(RB / "combinaison_bords.csv")
def fourchette(fich):
    g = pd.read_csv(B / f"synthese/{fich}", index_col=0, parse_dates=True)[DEB:FIN]
    return g, 100 * g.desert_bas.sum() / g.pm.sum(), 100 * g.desert_haut.sum() / g.pm_local.sum()
g6, lo6, hi6 = fourchette("fourchette_v2_jours_S6.csv"); g7, lo7, hi7 = fourchette("fourchette_v2_jours_S7_wwmetar.csv")
j = h.resample("D").mean(); j.index = j.index.tz_localize(None)

fig, ax = plt.subplots(3, 1, figsize=(11, 12.5), gridspec_kw={"height_ratios": [1.15, 1, 0.9]})
a = ax[0]; x = np.arange(len(j)); w = 0.36
a.bar(x - w / 2, j.obs, w, color="#d9d9d9", label="PM2.5 mesuré total (ambassade)")
a.vlines(x - w / 2, g6.desert_bas.reindex(j.index).values, g6.desert_haut.reindex(j.index).values, color=K_, lw=3,
         label="part désertique OBSERVÉE (borne basse – borne haute)")
m, b = FC * K * j.maison, FC * j.bords
a.bar(x + w / 2, m, w, color=OR, label=f"WRF notre schéma, C × {K:g}".replace(".", ","))
a.bar(x + w / 2, b, w, bottom=m, color=BL, label="WRF poussière entrée par les bords (CAMS)")
a.set_xticks(x, [f"{t:%d/%m}" for t in j.index], fontsize=8)
a.set(ylabel="PM2.5 journalier (µg/m³)", title=f"a) N'Djamena, fenêtre {FEN} ({txt}) : PM2.5 désertique, f = 0,72")
a.legend(frameon=False, fontsize=8, loc="upper left" if FEN == "F2" else "upper right")  # 19/12 : la tempête du 28/03 (heures saturées) passe sous la légende

a = ax[1]
a.axvspan(lo6, hi6, color="#e8c89a", alpha=0.6, lw=0, label=f"fourchette observée : {lo6:.0f} – {hi6:.0f} %")
a.axvspan(lo7, hi7, facecolor="none", edgecolor="#8a6d3b", hatch="///", lw=0, label=f"variante (temps présent METAR, S = 7) : {lo7:.0f} – {hi7:.0f} %")
for i, r in c.iloc[::-1].reset_index(drop=True).iterrows():
    ok = r.c9_haut >= lo6 and r.c9_bas <= hi6; col = OR if ok else GR
    a.plot([r.c9_bas, r.c9_haut], [i, i], color=col, lw=6, solid_capstyle="butt")
    a.plot(r.c9_central, i, "o", color="white", mec=col, ms=7)
    a.text(r.c9_haut + 1.2, i, f"{r.c9_bas:.0f}–{r.c9_haut:.0f} %  (bords : {r['part_bords_%']:.0f} %)", va="center", fontsize=8, color=K_)
def cas_clair(t):
    import re as _re
    m = _re.match(r"(J[23]) C ×([0-9.]+) \((recalculé|écrit)\)", t)
    if m:
        qui = "jumeau de la fenêtre" if m.group(1) == "J2" else "facteur commun"
        opt = "optique corrigée" if m.group(3) == "recalculé" else "ancienne optique"
        return f"+ bords, C × {m.group(2)} ({qui}, {opt})".replace(".", ",")
    t = {"J0 bords seuls": "bords seuls (sans émission)", "Maison seule (C tel quel)": "notre schéma seul (C tel quel)",
         "J1 C tel quel": "+ bords, C tel quel"}.get(t, t)
    return t.replace("Info : C ", "info : + bords, C ").replace("(bilan net seul, masse)", "(bilan net seul)").replace(".", ",")
a.set_yticks(range(len(c)), [cas_clair(t) for t in c.cas.iloc[::-1]], fontsize=8)
a.set(xlim=(0, 100), xlabel="part désertique du PM2.5 mesuré (%)",
      title="b) Test de la part désertique : orange = réussi, gris = échec\n(entre parenthèses : part venue des bords)")
a.legend(frameon=True, framealpha=0.92, edgecolor="none", fontsize=8, loc="lower right")

jours = pd.date_range(DEB, FIN, freq="D")
mm, mb = af.modis(RM, jours), af.modis(RB, jours)
mm, mb = mm[mm.zone == "ndjamena"].set_index("t"), mb[mb.zone == "ndjamena"].set_index("t")
mb = mb.reindex(mm.index); a = ax[2]; x = np.arange(len(mm))
a.bar(x, K * mm.wrf, 0.6, color=OR, label=f"WRF notre schéma, C × {K:g}".replace(".", ","))
a.bar(x, mb.wrf / B0, 0.6, bottom=K * mm.wrf, color=BL, label=f"WRF bords (AOD ÷ {B0:g}, correction de l'optique)".replace(".", ","))
a.plot(x, mm.modis, "D", color=K_, ms=5, label=f"MODIS AOD totale (moy. {mm.modis.mean():.2f})".replace(".", ","))
a.set_xticks(x, [f"{t:%d/%m}\n{'T' if t.hour == 9 else 'A'}" for t in mm.index], fontsize=7)
tot = (K * mm.wrf + mb.wrf / B0).mean()
a.set_ylabel("AOD 550 nm"); a.set_title(f"c) Colonne à N'Djamena, passages MODIS (T 09, A 12 UTC) : WRF / MODIS = ×{tot / mm.modis.mean():.2f} ".replace(".", ",")
      + "(test de la colonne : 0,5–2)", fontsize=10)
a.legend(frameon=False, fontsize=8, loc="upper right")
fig.tight_layout(); out = B / f"synthese/fig_bords_seuls_{FEN}_v2.png"; fig.savefig(out, dpi=130); print(out)
