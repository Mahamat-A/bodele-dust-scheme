"""Étape 5 du schéma d'émission maison : caler l'amplitude C (kg/s) par un BILAN DE MASSE autour du complexe de Bodélé — 10/12/2026.
Émission prévue (étape 4, notre carte) : E(t) = Σ S × U³(1 + Ut/U)(1 − Ut²/U²) × aire, sur le complexe (15,5–18 N ; 14,5–19,5 E),
Ut = 9,2 m/s, U = vent 10 m ERA5 ; émission en kg/s = C × E(t).
Émission « observée » = flux NET sortant de poussière à travers les 4 bords de la boîte, au passage de MODIS :
  masse de la colonne M = AOD Deep Blue / MEE, MEE = 0,6 m²/g (sensibilité 0,4 et 0,9) ;
  vent de transport = moyenne des vents ERA5 à 925, 850 et 700 hPa au point le plus proche ;
  flux = Σ M × (vent · normale sortante) × longueur ; Terra ↔ ERA5 09 UTC, Aqua ↔ 12 UTC.

Règles écrites AVANT le calcul :
  - un passage n'est gardé que si chacun des 4 bords a ≥ 70 % de pixels MODIS valides (les manquants = moyenne du bord) ;
  - C = pente de la régression passant par l'origine de l'émission observée sur E(t), sur les passages avec E(t) > 0 ;
    C calculé séparément sur les 5 fenêtres de la carte (F4, F5, F6, F8, F10) et sur les 5 fenêtres de test (F1, F2, F3, F7, F9) ;
  - contrôle CAMS EAC4 (duaod550, 0,75°) avec le même bilan, sur F1, F2, F3, F5 (seules fenêtres téléchargées).
  Prédictions : P1 corrélation flux observé / E(t) > 0,4 ; P2 C(carte) et C(test) à moins d'un facteur 1,5 l'un de l'autre ;
                P3 C(CAMS) plus bas que C(MODIS), d'un facteur 1,5 à 2 (le rapport MODIS/CAMS valait 1,75 dans le projet N'Djamena) ;
                P4 les jours les plus forts, émission du complexe de l'ordre de 0,5 à 3 Tg/jour (ordre de grandeur publié pour Bodélé,
                   à vérifier dans la littérature après le calcul).
  Limites : dépôts dans la boîte négligés (estimation basse) ; MODIS rate les panaches très épais ; MEE incertaine ; flux instantané
            traité comme un débit constant (état stationnaire).
  calage_amplitude.py  ->  synthese/calage_amplitude.txt, .csv, synthese/fig_calage_amplitude.png
"""
import glob, re, sys
from pathlib import Path
import numpy as np, pandas as pd, netCDF4, eccodes
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

B = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(B / "scripts")); import modis_gibs
BOX = (15.5, 18.0, 14.5, 19.5); UT = 9.2; MEE = 0.6
FEN = {"F1": ("2020-21_propre", "2021-01-06", "2021-01-19"), "F2": ("2020-21_poussiere", "2021-03-18", "2021-03-31"),
       "F3": ("2021-22_propre", "2021-12-19", "2022-01-01"), "F4": ("2021-22_poussiere", "2022-03-15", "2022-03-28"),
       "F5": ("2022-23_propre", "2022-12-09", "2022-12-22"), "F6": ("2022-23_poussiere", "2023-02-08", "2023-02-21"),
       "F7": ("2023-24_propre", "2023-12-03", "2023-12-16"), "F8": ("2023-24_poussiere", "2024-01-24", "2024-02-06"),
       "F9": ("2024-25_propre", "2025-02-08", "2025-02-21"), "F10": ("2024-25_poussiere", "2025-02-25", "2025-03-10")}
CARTE = {"F4", "F5", "F6", "F8", "F10"}
R_T = 6.371e6

# --- vent 10 m (émission prévue) et vents en altitude (transport), ERA5
sfc = {}
with open(B / "era5/era5_sfc_fenetres.grib", "rb") as f:
    while True:
        g = eccodes.codes_grib_new_from_file(f)
        if g is None: break
        nm = eccodes.codes_get(g, "shortName")
        if nm in ("10u", "10v", "swvl1"):
            t = pd.Timestamp(str(eccodes.codes_get(g, "dataDate")) + f"{eccodes.codes_get(g, 'dataTime'):04d}")
            sfc[(nm, t)] = eccodes.codes_get_values(g).reshape(eccodes.codes_get(g, "Nj"), eccodes.codes_get(g, "Ni"))
        eccodes.codes_release(g)
alt = {}
for w, (fic, d0, d1) in FEN.items():
    p = B / f"era5/era5_{fic}_pl.grib"
    if not p.exists(): continue
    with open(p, "rb") as f:
        while True:
            g = eccodes.codes_grib_new_from_file(f)
            if g is None: break
            if eccodes.codes_get(g, "shortName") in ("u", "v") and eccodes.codes_get(g, "level") in (925, 850, 700) \
                    and eccodes.codes_get(g, "dataTime") in (900, 1200):
                t = pd.Timestamp(str(eccodes.codes_get(g, "dataDate")) + f"{eccodes.codes_get(g, 'dataTime'):04d}")
                k = (eccodes.codes_get(g, "shortName"), t)
                v = eccodes.codes_get_values(g).reshape(eccodes.codes_get(g, "Nj"), eccodes.codes_get(g, "Ni"))
                alt[k] = alt.get(k, 0) + v / 3.0
            eccodes.codes_release(g)
elat, elon = np.linspace(28, 0, 113), np.linspace(0, 32, 129); ELA, ELO = np.meshgrid(elat, elon, indexing="ij")

# --- émission prévue (notre carte) sur le complexe
freq = np.load(B / "synthese/carte_sources_1deg_A5fen.npy")
dom = (ELA >= 10) & (ELA < 23) & (ELO >= 3) & (ELO < 26)
S = np.where(dom, np.nan_to_num(freq[np.clip((ELA - 10).astype(int), 0, 12), np.clip((ELO - 3).astype(int), 0, 22)]), 0.0)
S = S / S[S > 0].mean()
aire = (R_T * np.radians(0.25)) ** 2 * np.cos(np.radians(ELA))
mB = (ELA >= BOX[0]) & (ELA <= BOX[1]) & (ELO >= BOX[2]) & (ELO <= BOX[3])


def E_prev(t):
    U = np.hypot(sfc[("10u", t)], sfc[("10v", t)])
    Q = np.where(U > UT, U ** 3 * (1 + UT / U) * (1 - (UT / np.maximum(U, 1e-6)) ** 2), 0.0); Q[sfc[("swvl1", t)] > 0.10] = 0
    return float((S * Q * aire)[mB].sum())


def bilan(aod, la, lo, t, mee):
    """Flux net sortant (kg/s) à travers les 4 bords ; None si un bord a < 70 % de pixels valides."""
    if ("u", t) not in alt: return None
    U, V = alt[("u", t)], alt[("v", t)]
    tot = 0.0
    for bord in ("N", "S", "E", "O"):
        if bord in ("N", "S"):
            i = np.abs(la - (BOX[1] if bord == "N" else BOX[0])).argmin(); j = (lo >= BOX[2]) & (lo <= BOX[3])
            a = aod[i, j]; pla, plo = np.full(j.sum(), la[i]), lo[j]; dl = R_T * np.radians(abs(lo[1] - lo[0])) * np.cos(np.radians(la[i]))
        else:
            j = np.abs(lo - (BOX[3] if bord == "E" else BOX[2])).argmin(); i = (la >= BOX[0]) & (la <= BOX[1])
            a = aod[i, j]; pla, plo = la[i], np.full(i.sum(), lo[j]); dl = R_T * np.radians(abs(la[1] - la[0]))
        ok = np.isfinite(a)
        if ok.mean() < 0.7: return None
        a = np.where(ok, a, np.nanmean(a))
        ii = np.abs(elat[:, None] - pla[None, :]).argmin(0); jj = np.abs(elon[:, None] - plo[None, :]).argmin(0)
        vn = {"N": V[ii, jj], "S": -V[ii, jj], "E": U[ii, jj], "O": -U[ii, jj]}[bord]
        tot += float(np.sum(a / (mee * 1000.0) * vn * dl))        # AOD / (m²/kg) × m/s × m = kg/s
    return tot


# --- MODIS
tab = modis_gibs.table(); rows = []
for f in sorted(glob.glob(str(B / "donnees/modis/*_DB_*.png"))):
    j = pd.Timestamp(re.search(r"(\d{4}-\d{2}-\d{2})", f).group(1)); sat = "Terra" if "Terra" in f else "Aqua"
    w = next((k for k, (_, d0, d1) in FEN.items() if pd.Timestamp(d0) <= j <= pd.Timestamp(d1)), None)
    if w is None: continue
    t = j + pd.Timedelta(hours=9 if sat == "Terra" else 12)
    if ("10u", t) not in sfc: continue
    a, la, lo, _, _ = modis_gibs.lire(f, tab)
    r = {"fenetre": w, "t": t, "sat": sat, "E": E_prev(t)}
    for m_ in (0.4, 0.6, 0.9): r[f"F_mee{m_}"] = bilan(a, la, lo, t, m_)
    rows.append(r)
D = pd.DataFrame(rows); D = D[D.F_mee0_6.notna()] if "F_mee0_6" in D else D
D = D[D["F_mee0.6"].notna()].copy()

# --- CAMS (contrôle)
crow = []
for w in ("F1", "F2", "F3", "F5"):
    with netCDF4.Dataset(B / f"donnees/cams_domaine/cams_eac4_domaine_{w}.nc") as d:
        tt = pd.to_datetime(d["valid_time"][:], unit="s"); la = np.asarray(d["latitude"][:]); lo = np.asarray(d["longitude"][:])
        du = np.asarray(d["duaod550"][:])
    for k, t in enumerate(tt):
        if t.hour not in (9, 12) or ("10u", t) not in sfc or not (pd.Timestamp(FEN[w][1]) <= t.normalize() <= pd.Timestamp(FEN[w][2])): continue
        F = bilan(du[k], la, lo, t, MEE)
        if F is not None: crow.append({"fenetre": w, "t": t, "E": E_prev(t), "F_cams": F})
C_ = pd.DataFrame(crow)


def pente(x, y):
    m = x > 0
    return float((x[m] * y[m]).sum() / (x[m] ** 2).sum()) if m.sum() else np.nan


col = "F_mee0.6"; act = D.E > 0
cC = pente(D.E[D.fenetre.isin(CARTE)].values, D[col][D.fenetre.isin(CARTE)].values)
cT = pente(D.E[~D.fenetre.isin(CARTE)].values, D[col][~D.fenetre.isin(CARTE)].values)
cA = pente(D.E.values, D[col].values)
cM_cams = pente(D.E[D.fenetre.isin(["F1", "F2", "F3", "F5"])].values, D[col][D.fenetre.isin(["F1", "F2", "F3", "F5"])].values)
cCAMS = pente(C_.E.values, C_.F_cams.values) if len(C_) else np.nan
r_all = np.corrcoef(D.E, D[col])[0, 1]; r_act = np.corrcoef(D.E[act], D[col][act])[0, 1] if act.sum() > 2 else np.nan
# émission journalière (Tg/jour) du complexe, toutes les heures ERA5 de chaque jour des 10 fenêtres, avec C (toutes fenêtres)
jours = {}
for (nm, t) in sfc:
    if nm != "10u" or ("swvl1", t) not in sfc: continue
    if any(pd.Timestamp(d0) <= t.normalize() <= pd.Timestamp(d1) for _, d0, d1 in FEN.values()):
        jours.setdefault(t.normalize(), []).append(E_prev(t))
Ej = pd.Series({j: np.mean(v) for j, v in jours.items() if len(v) >= 7}).sort_index()
Tg = cA * Ej * 86400 / 1e9

L = [f"Étape 5 — calage de l'amplitude C par bilan de masse (complexe de Bodélé {BOX}) — {pd.Timestamp.now():%d/%m/%Y}",
     f"Passages MODIS gardés (4 bords ≥ 70 % valides, ERA5 dispo) : {len(D)} (dont {int(act.sum())} avec émission prévue > 0)",
     f"P1 : corrélation flux observé / émission prévue : tous {r_all:+.2f} ; passages avec E > 0 : {r_act:+.2f} (prédit > 0,4)",
     f"Flux net observé (MEE 0,6) : médiane {D[col].median():+.0f} kg/s ; quand E = 0 : médiane {D[col][~act].median():+.0f} kg/s ; quand E > 0 : {D[col][act].median():+.0f} kg/s",
     f"C (kg/s par unité) : fenêtres carte {cC:.3g} ; fenêtres test {cT:.3g} ; rapport {cC / cT:.2f} (P2 : prédit 0,67–1,5) ; toutes {cA:.3g}",
     f"Sensibilité à la MEE : C × {pente(D.E.values, D['F_mee0.4'].values) / cA:.2f} (0,4 m²/g) et × {pente(D.E.values, D['F_mee0.9'].values) / cA:.2f} (0,9 m²/g)",
     f"P3 : CAMS {len(C_)} passages ; C(CAMS) {cCAMS:.3g} contre C(MODIS, mêmes fenêtres F1–F3, F5) {cM_cams:.3g} → rapport MODIS/CAMS {cM_cams / cCAMS:.2f} (prédit 1,5–2)",
     f"P4 : émission journalière du complexe (C toutes fenêtres, MEE 0,6) : médiane {Tg.median():.2f} Tg/j, 90e centile {Tg.quantile(.9):.2f}, "
     f"max {Tg.max():.2f} Tg/j ({Tg.idxmax():%d/%m/%Y}) ; jours > 0 : {int((Tg > 0).sum())} / {len(Tg)}",
     f"Moyenne sur les jours des 10 fenêtres : {Tg.mean():.2f} Tg/j (≈ {Tg.mean() * 365:.0f} Tg/an si ces jours étaient représentatifs de l'année — ils ne le sont pas : saison sèche seulement)"]
txt = "\n".join(L); print(txt); (B / "synthese/calage_amplitude.txt").write_text(txt + "\n")
D.to_csv(B / "synthese/calage_amplitude.csv", index=False, float_format="%.4g")

fig, ax = plt.subplots(1, 3, figsize=(19, 5.3))
a = ax[0]
for grp, c, lab in ((D.fenetre.isin(CARTE), "#d4531a", f"map windows (C = {cC:.2g})"), (~D.fenetre.isin(CARTE), "#2c5d8f", f"test windows (C = {cT:.2g})")):
    a.plot(D.E[grp], D[col][grp] / 1e3, "o", color=c, ms=4.5, alpha=0.8, label=lab)
xx = np.linspace(0, D.E.max(), 10); a.plot(xx, cA * xx / 1e3, "k-", lw=1.2, label=f"fit through 0, all (C = {cA:.2g})")
a.axhline(0, color="0.6", lw=0.8)
a.set(xlabel="predicted emission E (our formula, arbitrary units)", ylabel="observed net dust outflow (t/s, MODIS + ERA5 winds)",
      title=f"Calibration of C: mass budget of the Bodélé complex\n(r = {r_all:+.2f}; MEE 0.6 m²/g)")
a.legend(fontsize=8, frameon=False); a.spines[["top", "right"]].set_visible(False)
b = ax[1]
if len(C_):
    b.plot(C_.E, C_.F_cams / 1e3, "s", color="#7a7a7a", ms=4.5, label=f"CAMS EAC4 (C = {cCAMS:.2g})")
    m4 = D.fenetre.isin(["F1", "F2", "F3", "F5"]); b.plot(D.E[m4], D[col][m4] / 1e3, "o", color="#d4531a", ms=4.5, label=f"MODIS, same windows (C = {cM_cams:.2g})")
b.axhline(0, color="0.6", lw=0.8); b.set(xlabel="predicted emission E", ylabel="net dust outflow (t/s)", title="Check: CAMS vs MODIS (F1, F2, F3, F5)")
b.legend(fontsize=8, frameon=False); b.spines[["top", "right"]].set_visible(False)
c = ax[2]; c.bar(range(len(Tg)), Tg.values, color="#d4531a", width=0.9)
rupt = np.where(np.diff(Tg.index.values).astype("timedelta64[D]").astype(int) > 1)[0]
for r_ in rupt: c.axvline(r_ + 0.5, color="0.6", lw=0.8, ls="--")
c.set(xlabel="days of the 10 windows, end to end (dashed: next window)", ylabel="Tg per day",
      title="Calibrated daily emission of the Bodélé complex\n(C from all windows, MEE 0.6 m²/g)")
c.spines[["top", "right"]].set_visible(False)
out = B / "synthese/fig_calage_amplitude.png"; fig.tight_layout(); fig.savefig(out, dpi=100, bbox_inches="tight"); print(out)
