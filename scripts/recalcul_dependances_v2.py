"""Recalcul (15/12/2026) des résultats du schéma maison qui utilisaient la fourchette observée v1 (défaut B1), avec la fourchette v2
(fourchette_observee_v2.py ; principale S = 6 km ; variantes S = 7 km et temps présent des METAR seuls).
Rien d'autre ne change : E1, N, I2 (lien_ndjamena_v2.csv) et les classes d'origine des trajectoires (origine_poussiere_observee_925/850.csv)
sont repris tels quels. Mêmes règles et mêmes seuils que dans les scripts d'origine.
Sortie : synthese/recalcul_dependances_v2.txt"""
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import spearmanr, rankdata
B = Path(__file__).resolve().parents[1]; S = B / "synthese"
def partielle(x, y, z):
    rx, ry, rz = rankdata(x), rankdata(y), rankdata(z)
    ex = rx - np.polyval(np.polyfit(rz, rx, 1), rz); ey = ry - np.polyval(np.polyfit(rz, ry, 1), rz); return np.corrcoef(ex, ey)[0, 1]
def part_cv(S_, col):
    pred = pd.Series(index=S_.index, dtype=float)
    for s in S_.saison.unique():
        tr, te = S_.saison != s, S_.saison == s; a, b = np.polyfit(S_.I2[tr], S_[col][tr], 1); pred[te] = a * S_.I2[te]
    return 100 * pred.mean() / S_[col].mean()
lien = pd.read_csv(S / "lien_ndjamena_v2.csv", index_col=0, parse_dates=True)
V1 = pd.DataFrame({"obs_bas": pd.read_csv(S / "part_desertique_observee_jours.csv", parse_dates=["t"]).set_index("t").desert_large,
                   "obs_haut": pd.read_csv(S / "borne_haute_observee_jours.csv", parse_dates=["t"]).set_index("t").desert_haut}).dropna()
VAR = {"v1 (publiée, défaut B1)": None, "v2 principale S6": "S6", "v2 S7": "S7", "v2 ww METAR S6": "S6_wwmetar", "v2 ww METAR S7": "S7_wwmetar"}
L = ["Recalcul des résultats dépendant de la fourchette observée (v1 → v2), 15/12/2026", ""]
L.append("1) Étape 6A v2 — lien Bodélé → N'Djamena, jours de TEST (règles du 10/12 : E1 > 0,4 ; partielle E1|N > 0,3 ; I2 > 0,3)")
for nom, v in VAR.items():
    D = lien.copy()
    if not v:   # 19/12/2026 : la table du lien porte désormais la fourchette v2 ; la v1 est relue dans ses propres fichiers
        D = D.drop(columns=["obs_bas", "obs_haut"]).join(V1, how="inner")
    if v:
        g = pd.read_csv(S / f"fourchette_v2_jours_{v}.csv", index_col=0, parse_dates=True)
        D = D.join(g[["desert_bas", "desert_haut"]], how="inner"); D["obs_bas"], D["obs_haut"] = D.desert_bas, D.desert_haut
    T = D[D.test].dropna(subset=["obs_bas", "obs_haut", "E1", "N"])
    e1, e1h = spearmanr(T.E1, T.obs_bas).statistic, spearmanr(T.E1, T.obs_haut).statistic; pa = partielle(T.E1, T.obs_bas, T.N)
    i2, i2h = spearmanr(T.I2, T.obs_bas).statistic, spearmanr(T.I2, T.obs_haut).statistic
    ok = "TENUES" if (e1 > 0.4 and pa > 0.3 and i2 > 0.3) else "PAS TOUTES TENUES"
    L.append(f"  {nom:26s} {len(T)} j : E1 {e1:+.2f} (haute {e1h:+.2f}) ; E1|N {pa:+.2f} ; I2 {i2:+.2f} (haute {i2h:+.2f}) ; part via I2 {part_cv(T, 'obs_bas'):.0f} % (haute {part_cv(T, 'obs_haut'):.0f} %) → règles {ok}")
    # par saison
    L.append("      E1 par saison (borne basse) : " + " ; ".join(f"{s}-{str(s + 1)[2:]} {spearmanr(x.E1, x.obs_bas).statistic:+.2f}" for s, x in T.groupby("saison")))
    if nom.startswith("v2 principale"):
        nov = T[T.index.month == 11]; L.append(f"      novembre seul : E1 {spearmanr(nov.E1, nov.obs_bas).statistic:+.2f} ({len(nov)} j) ; borne basse moyenne nov. {D[D.index.month == 11].obs_bas.mean():.1f} µg/m³ contre déc.–mars {D[D.index.month != 11].obs_bas.mean():.1f}")
L.append("\n2) Origine de la poussière observée (rétrotrajectoires, décembre–mars ; classes reprises de origine_poussiere_observee_{925,850}.csv)")
for lev in (925, 850):
    o = pd.read_csv(S / f"origine_poussiere_observee_{lev}.csv", index_col=0, parse_dates=True)
    o = o[o.index.month.isin([12, 1, 2, 3])]
    for nom, v in VAR.items():
        if v:
            g = pd.read_csv(S / f"fourchette_v2_jours_{v}.csv", index_col=0, parse_dates=True); x = o.join(g[["desert_bas", "desert_haut"]], how="inner").dropna(subset=["desert_bas"])
            bas, hau = x.desert_bas, x.desert_haut
        else:
            x = o.drop(columns=["bas", "haut"]).join(V1.rename(columns={"obs_bas": "bas", "obs_haut": "haut"}), how="inner").dropna(subset=["bas"]); bas, hau = x.bas, x.haut
        parts = {c: 100 * (x[c] * bas).sum() / bas.sum() for c in ("Bodélé", "Est", "Nord", "Sud-Ouest")}
        ph = {c: 100 * (x[c] * hau).sum() / hau.sum() for c in ("Bodélé", "Est")}
        bod = x[x["Bodélé"] >= 0.75]; m1, m0 = bas[bod.index][bod.E1 > 0].mean(), bas[bod.index][bod.E1 == 0].mean()
        L.append(f"  {lev} hPa {nom:26s} {len(x)} j : Bodélé {parts['Bodélé']:.0f} % (haute {ph['Bodélé']:.0f}) ; Est {parts['Est']:.0f} % (haute {ph['Est']:.0f}) ; Nord {parts['Nord']:.0f} ; SO {parts['Sud-Ouest']:.0f} ;"
                 f" jours « Bodélé » E1 > 0 : {m1:.0f} contre E1 = 0 : {m0:.0f} µg/m³")
txt = "\n".join(L); print(txt); (S / "recalcul_dependances_v2.txt").write_text(txt + "\n")
