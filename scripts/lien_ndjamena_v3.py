"""Étape 6A (règles de la version 2 du test ; observation version 3 du 22/12/2026) — lien Bodélé → N'Djamena testé sur les jours HORS fenêtres (test indépendant) — règles fixées le 10/12/2026.
Historique : la version 1 (lien_ndjamena.py fenetres, 154 jours des 10 fenêtres) a montré que l'indice à trajectoire unique échoue
(2 % des lâchers passent à < 150 km ; Spearman +0,10) et que l'émission de Bodélé de la veille (E1) suit bien la poussière (+0,66).
Les règles ci-dessous ont été FIXÉES APRÈS la version 1 et AVANT d'avoir les données ERA5 des autres jours (accord de l'auteur, 10/12).

Données : ERA5 des 5 saisons sèches (era5/saisons_seches : surface du CDS ; vents 925 et 850 hPa du CDS « pl2_0.grib » ou, à défaut,
          de l'archive NCAR) ; poussière désertique observée (bornes basse et haute), 639 jours.
Jeu de TEST = jours valides EN DEHORS des 10 fenêtres entières (F1–F10, dates complètes) ; les jours des fenêtres sont rapportés à part.
  Correction du 10/12/2026 (audit, AVANT tout lancement sur les données hors fenêtres) : la version précédente définissait le test comme
  « jours absents de lien_ndjamena_fenetres.csv » ; 17 jours de fenêtres y manquaient (3–12/01/2021, perdus par un fichier ERA5
  interrompu, et le premier jour de chaque fenêtre, sans veille) et auraient été comptés « jamais vus ». Les règles 1 et 2 sont inchangées.
  Les champs ERA5 sont gardés en simple précision (mémoire), sans effet sur les résultats.

Règle 1 — E1 : émission du complexe de Bodélé (notre carte, Ut = 9,2 m/s, C = 2,74e-11) de la VEILLE, sans transport.
   Prédictions sur le test : Spearman(E1, poussière borne basse) > 0,4 ; corrélation partielle de Spearman E1 | N > 0,3,
   N = composante du vent à 925 hPa à N'Djamena le long de l'axe barycentre → N'Djamena (moyenne du jour, ≥ 0).
Règle 2 — I2 : transport plus réaliste. À 06, 09, 12 et 15 UTC, une trajectoire 2D depuis le CENTRE DE CHAQUE CASE SOURCE de 1°
   du complexe (cases dont la fréquence de débuts > 0), séparément avec le vent à 925 hPa et à 850 hPa (moitié de l'émission
   de la case sur chaque niveau), pas de 15 min, Heun, 72 h ; « arrivée » = premier passage à moins de 300 km de l'ambassade ;
   I2(jour) = Σ émission × 3 h des trajectoires arrivées ce jour-là.
   Prédiction sur le test : Spearman(I2, poussière borne basse) > 0,3.
   Part de la poussière désertique de N'Djamena expliquée par Bodélé : régression poussière = a × I2 + b, validation croisée
   en laissant une saison de côté (sur le test) ; part = moyenne(a × I2) / moyenne(poussière), bornes basse et haute.
Limites : trajectoires 2D sans dispersion ni dépôt ; cause commune possible (un coup d'Harmattan fait émettre Bodélé ET amène
          d'autres poussières) ; la part est conditionnelle à I2 et n'est qu'un ordre de grandeur.
  lien_ndjamena_v3.py  ->  synthese/lien_ndjamena_v3.txt, .csv, synthese/fig_lien_ndjamena_v3.png
Version 3 (22/12/2026) : seule l'observation change (jours et limites de synthese/fourchette_v3_jours.csv) ; E1, N, I2 et les règles sont inchangés.
"""
import glob
from pathlib import Path
import numpy as np, pandas as pd, eccodes, netCDF4
from scipy.stats import spearmanr, rankdata
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

B = Path(__file__).resolve().parents[1]
BOX = (15.5, 18.0, 14.5, 19.5); UT = 9.2; C = 2.74e-11; ND = (12.1348, 15.0557); RAYON = 300.0; R_T = 6.371e6
DT = 900.0; NPAS = int(72 * 3600 / DT)

# --- ERA5 : surface (CDS) et vents 925 / 850 (CDS pl2_0.grib sinon NCAR)
sfc, W = {}, {}
for f in sorted(glob.glob(str(B / "era5/saisons_seches/sfc_*.grib"))):
    with open(f, "rb") as fh:
        while True:
            g = eccodes.codes_grib_new_from_file(fh)
            if g is None: break
            nm = eccodes.codes_get(g, "shortName")
            if nm in ("10u", "10v", "swvl1"):
                t = pd.Timestamp(str(eccodes.codes_get(g, "dataDate")) + f"{eccodes.codes_get(g, 'dataTime'):04d}")
                sfc[(nm, t)] = eccodes.codes_get_values(g).reshape(eccodes.codes_get(g, "Nj"), eccodes.codes_get(g, "Ni")).astype(np.float32)
            eccodes.codes_release(g)
src_pl = "CDS"
pl_cds = sorted(glob.glob(str(B / "era5/saisons_seches/pl2_*.grib")))
if pl_cds:
    for f in pl_cds:
        with open(f, "rb") as fh:
            while True:
                g = eccodes.codes_grib_new_from_file(fh)
                if g is None: break
                nm, lev = eccodes.codes_get(g, "shortName"), eccodes.codes_get(g, "level")
                if nm in ("u", "v") and lev in (925, 850):
                    t = pd.Timestamp(str(eccodes.codes_get(g, "dataDate")) + f"{eccodes.codes_get(g, 'dataTime'):04d}")
                    W[(nm, lev, t)] = eccodes.codes_get_values(g).reshape(eccodes.codes_get(g, "Nj"), eccodes.codes_get(g, "Ni")).astype(np.float32)
                eccodes.codes_release(g)
else:
    src_pl = "NCAR"
    for f in sorted(glob.glob(str(B / "era5/saisons_seches/ncar_pl/*.nc"))):
        nom = Path(f).name; var, lev = nom[0], int(nom[1:4])
        with netCDF4.Dataset(f) as d:
            tt = pd.to_datetime(netCDF4.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False)); x = np.asarray(d[var][:, 0])
        for k, t in enumerate(tt): W[(var.lower(), lev, t)] = x[k]
TW = {lev: pd.DatetimeIndex(sorted(t for (c, l, t) in W if c == "u" and l == lev and ("v", lev, t) in W)) for lev in (925, 850)}
elat, elon = np.linspace(28, 0, 113), np.linspace(0, 32, 129); ELA, ELO = np.meshgrid(elat, elon, indexing="ij")
T_sfc = sorted(t for (n, t) in sfc if n == "10u" and ("swvl1", t) in sfc and ("10v", t) in sfc)

# --- carte, cases sources du complexe, émission par case
freq = np.load(B / "synthese/carte_sources_1deg_A5fen.npy")   # carte des 5 fenêtres F4, F5, F6, F8, F10, figée pour ce test (10/12)
dom = (ELA >= 10) & (ELA < 23) & (ELO >= 3) & (ELO < 26)
iy, ix = np.clip((ELA - 10).astype(int), 0, 12), np.clip((ELO - 3).astype(int), 0, 22)
S = np.where(dom, np.nan_to_num(freq[iy, ix]), 0.0); S /= S[S > 0].mean()
aire = (R_T * np.radians(0.25)) ** 2 * np.cos(np.radians(ELA))
mB = (ELA >= BOX[0]) & (ELA <= BOX[1]) & (ELO >= BOX[2]) & (ELO <= BOX[3])
cases = [(a, b) for a in range(13) for b in range(23)
         if np.nan_to_num(freq[a, b]) > 0 and BOX[0] <= 10 + a + 0.5 <= BOX[1] and BOX[2] <= 3 + b + 0.5 <= BOX[3]]
masques = [mB & (iy == a) & (ix == b) for a, b in cases]
P0 = np.array([[10 + a + 0.5, 3 + b + 0.5] for a, b in cases])
w_ = S * aire * mB; LAT0, LON0 = (w_ * ELA).sum() / w_.sum(), (w_ * ELO).sum() / w_.sum()


def emis_cases(t):
    U = np.hypot(sfc[("10u", t)], sfc[("10v", t)])
    Q = np.where(U > UT, U ** 3 * (1 + UT / U) * (1 - (UT / np.maximum(U, 1e-6)) ** 2), 0.0); Q[sfc[("swvl1", t)] > 0.10] = 0
    e = S * Q * aire * C
    return np.array([e[m].sum() for m in masques])                 # kg/s par case


def vent(lev, t, la, lo):
    """Vents interpolés pour un vecteur de positions (bilinéaire, linéaire en temps) ; NaN hors grille ou hors données."""
    T = TW[lev]; k = T.searchsorted(t, side="right") - 1
    if k < 0 or k + 1 >= len(T) or (T[k + 1] - T[k]) > pd.Timedelta(hours=3): return None
    f = (t - T[k]) / (T[k + 1] - T[k])
    fi = (28 - la) / 0.25; fj = lo / 0.25; i = np.floor(fi).astype(int); j = np.floor(fj).astype(int)
    ok = (i >= 0) & (i < 112) & (j >= 0) & (j < 128); i, j = np.clip(i, 0, 111), np.clip(j, 0, 127); di, dj = fi - i, fj - j
    out = []
    for c in ("u", "v"):
        a0, a1 = W[(c, lev, T[k])], W[(c, lev, T[k + 1])]; a = (1 - f) * a0 + f * a1
        v = (1 - di) * (1 - dj) * a[i, j] + (1 - di) * dj * a[i, j + 1] + di * (1 - dj) * a[i + 1, j] + di * dj * a[i + 1, j + 1]
        out.append(np.where(ok, v, np.nan))
    return out


def dist_km(la, lo):
    return R_T / 1e3 * np.hypot(np.radians(la - ND[0]), np.radians(lo - ND[1]) * np.cos(np.radians(ND[0])))


I2 = {}; Ej = {}; n_traj = n_arr = 0
for t in T_sfc:
    e = emis_cases(t); Ej[t.normalize()] = Ej.get(t.normalize(), 0.0) + e.sum() * 3 * 3600
    if t.hour not in (6, 9, 12, 15) or e.sum() <= 0: continue
    for lev in (925, 850):
        sel = e > 0; la, lo = P0[sel, 0].copy(), P0[sel, 1].copy(); m = e[sel] * 3 * 3600 * 0.5
        actif = np.ones(len(la), bool); tt = t; n_traj += len(la)
        for _ in range(NPAS):
            v1 = vent(lev, tt, la, lo)
            if v1 is None: break
            la1 = la + np.degrees(v1[1] * DT / R_T); lo1 = lo + np.degrees(v1[0] * DT / (R_T * np.cos(np.radians(la))))
            v2 = vent(lev, tt + pd.Timedelta(seconds=DT), la1, lo1)
            if v2 is None: break
            la = la + np.degrees(0.5 * (v1[1] + v2[1]) * DT / R_T); lo = lo + np.degrees(0.5 * (v1[0] + v2[0]) * DT / (R_T * np.cos(np.radians(la))))
            tt += pd.Timedelta(seconds=DT); actif &= np.isfinite(la) & np.isfinite(lo)
            arr = actif & (dist_km(la, lo) <= RAYON)
            if arr.any():
                I2[tt.normalize()] = I2.get(tt.normalize(), 0.0) + m[arr].sum(); n_arr += int(arr.sum()); actif &= ~arr
            if not actif.any(): break

# --- vent d'axe N et observations
ax_b = np.array([ND[1] - LON0, ND[0] - LAT0]); ax_b[0] *= np.cos(np.radians(14)); ax_b /= np.hypot(*ax_b)
iN, jN = np.abs(elat - ND[0]).argmin(), np.abs(elon - ND[1]).argmin()
N_ = pd.Series({t: max(0.0, W[("u", 925, t)][iN, jN] * ax_b[0] + W[("v", 925, t)][iN, jN] * ax_b[1]) for t in TW[925]})
N_ = N_.groupby(N_.index.normalize()).mean()
# jours et limites de la fourchette observée version 3 (22/12/2026)
fv2 = pd.read_csv(B / "synthese/fourchette_v3_jours.csv", index_col=0, parse_dates=True)
D = pd.DataFrame({"obs_bas": fv2.desert_bas, "obs_haut": fv2.desert_haut}).dropna()
Ej = pd.Series(Ej); D["E1"] = Ej.reindex(D.index - pd.Timedelta(days=1)).values; D["N"] = N_.reindex(D.index)
D["I2"] = pd.Series(I2).reindex(D.index).fillna(0.0); D["saison"] = np.where(D.index.month >= 11, D.index.year, D.index.year - 1)
D = D.dropna(subset=["E1", "N"])
FEN = {"F1": ("2021-01-03", "2021-01-20"), "F2": ("2021-03-15", "2021-04-01"), "F3": ("2021-12-16", "2022-01-02"), "F4": ("2022-03-12", "2022-03-29"),
       "F5": ("2022-12-06", "2022-12-23"), "F6": ("2023-02-05", "2023-02-22"), "F7": ("2023-11-30", "2023-12-17"), "F8": ("2024-01-21", "2024-02-07"),
       "F9": ("2025-02-05", "2025-02-21"), "F10": ("2025-02-22", "2025-03-11")}
jours_fen = pd.DatetimeIndex(sorted(set().union(*[set(pd.date_range(a, b)) for a, b in FEN.values()])))
D["test"] = ~D.index.isin(jours_fen)


def partielle(x, y, z):
    rx, ry, rz = rankdata(x), rankdata(y), rankdata(z)
    ex = rx - np.polyval(np.polyfit(rz, rx, 1), rz); ey = ry - np.polyval(np.polyfit(rz, ry, 1), rz); return np.corrcoef(ex, ey)[0, 1]


def part_cv(S_, col):
    pred = pd.Series(index=S_.index, dtype=float)
    for s in S_.saison.unique():
        tr, te = S_.saison != s, S_.saison == s; a, b = np.polyfit(S_.I2[tr], S_[col][tr], 1); pred[te] = a * S_.I2[te]
    return 100 * pred.mean() / S_[col].mean()


L = [f"Étape 6A, version 3 de l'observation — lien Bodélé → N'Djamena, règles fixées avant les jours hors fenêtres — vents {src_pl} — {pd.Timestamp.now():%d/%m/%Y}",
     f"Cases sources lâchées : {len(cases)} ; trajectoires {n_traj}, arrivées à < {RAYON:.0f} km : {n_arr} ({100 * n_arr / max(n_traj, 1):.0f} %)"]
for nom, S_ in (("TEST (jours jamais vus)", D[D.test]), ("jours des fenêtres (déjà vus)", D[~D.test])):
    if len(S_) < 10: L.append(f"\n{nom} : {len(S_)} jours, trop peu"); continue
    L += [f"\n{nom} : {len(S_)} jours valides",
          f"  Règle 1 — E1 : Spearman borne basse {spearmanr(S_.E1, S_.obs_bas).statistic:+.2f} (prédit > 0,4) | borne haute {spearmanr(S_.E1, S_.obs_haut).statistic:+.2f} ; "
          f"partielle E1 | N {partielle(S_.E1, S_.obs_bas, S_.N):+.2f} (prédit > 0,3) ; N seul {spearmanr(S_.N, S_.obs_bas).statistic:+.2f}",
          f"  Règle 2 — I2 : Spearman borne basse {spearmanr(S_.I2, S_.obs_bas).statistic:+.2f} (prédit > 0,3) | borne haute {spearmanr(S_.I2, S_.obs_haut).statistic:+.2f} ; "
          f"jours avec I2 > 0 : {int((S_.I2 > 0).sum())}",
          f"  Part de la poussière désertique expliquée par Bodélé (via I2, validation croisée par saison) : borne basse {part_cv(S_, 'obs_bas'):.0f} % ; borne haute {part_cv(S_, 'obs_haut'):.0f} %"]
txt = "\n".join(L); print(txt); (B / "synthese/lien_ndjamena_v3.txt").write_text(txt + "\n")
D.to_csv(B / "synthese/lien_ndjamena_v3.csv", index_label="t", float_format="%.4g")

T_ = D[D.test]
fig, ax = plt.subplots(1, 3, figsize=(20, 5.3), gridspec_kw={"width_ratios": [2.2, 1, 1]})
a = ax[0]; s0 = T_[T_.saison == 2023]; xa = s0.index
a.bar(xa, s0.obs_bas, color="#bbbbbb", width=0.9, label="observed desert dust at N'Djamena (lower limit, µg/m³)")
a2 = a.twinx(); a2.plot(xa, s0.E1 / 1e9, "-", color="#2c5d8f", lw=1.3, label="Bodélé emission the day before (E1, Tg)")
a2.plot(xa, s0.I2 / 1e9, "o", color="#d4531a", ms=3, label="Bodélé dust arriving (I2, Tg)")
a.set(ylabel="µg/m³", title="Season 2023-24 (test days): Bodélé emission vs observed desert dust at N'Djamena"); a2.set_ylabel("Tg")
h1, l1 = a.get_legend_handles_labels(); h2, l2 = a2.get_legend_handles_labels(); a.legend(h1 + h2, l1 + l2, fontsize=8, frameon=False, loc="upper left")
b = ax[1]; q = pd.qcut(T_.E1.rank(method="first"), 5, labels=False)
b.boxplot([T_.obs_bas[q == k] for k in range(5)], tick_labels=[f"Q{k + 1}" for k in range(5)], widths=0.5)
b.set(xlabel="Bodélé emission the day before, quintile (Q1 = lowest)", ylabel="observed desert dust (µg/m³, lower limit)", title="Test days: N'Djamena dust by Bodélé emission")
b.spines[["top", "right"]].set_visible(False)
c = ax[2]; vals = [spearmanr(T_.E1, T_.obs_bas).statistic, partielle(T_.E1, T_.obs_bas, T_.N), spearmanr(T_.I2, T_.obs_bas).statistic, spearmanr(T_.N, T_.obs_bas).statistic]
nm = ["E1 (Bodélé, day before)", "E1 given the axis wind", "I2 (multi-trajectory)", "axis wind alone (N)"]
c.barh(range(4), vals, color=["#2c5d8f", "#6f93bd", "#d4531a", "#7a7a7a"]); c.set_yticks(range(4), nm)
for x_, y_ in ((0.4, 0), (0.3, 1), (0.3, 2)): c.plot([x_, x_], [y_ - 0.4, y_ + 0.4], "k--", lw=1)
c.axvline(0, color="k", lw=0.8); c.set(xlabel="Spearman (dashed: threshold fixed in advance)", title="Test days: pre-registered checks")
c.spines[["top", "right"]].set_visible(False)
out = B / "synthese/fig_lien_ndjamena_v3.png"; fig.tight_layout(); fig.savefig(out, dpi=100, bbox_inches="tight"); print(out)
