"""[COPIE 16/12/2026 : titres sans codes internes (T1, T3) ; PNG fig_schema_hors_ligne_v2.png] Étape 4 du schéma d'émission maison : la formule assemblée, testée HORS LIGNE contre des observations indépendantes — 10/12/2026.
Même loi de flux et même vent pour tous ; SEULE la carte des sources change :
  - NOTRE carte : fréquence des débuts SEVIRI de jour (carte_sources_1deg.npy, 5 fenêtres F4, F5, F6, F8, F10) ;
  - « AFWA » : pondération spatiale d'AFWA = EROD (Ginoux, somme des 3 classes, geo_em d01) × β(argile) du code
    (β = 10^(13,6 × min(argile, 0,2) − 6), argile CLAYFRAC de WPS) ; ce n'est PAS tout le schéma AFWA (pas de saltation par classe) ;
  - « GOCART » : EROD seule.
  Flux : E = S × U³ (1 + Ut/U)(1 − Ut²/U²) si U > Ut, U = vent 10 m ERA5 (0,25°, toutes les 3 h), Ut = 9,2 m/s (étape 3) ;
  E = 0 si swvl1 > 0,10. Chaque carte est normalisée (moyenne 1 sur les points source), l'amplitude ne compte pas.

Règles écrites AVANT le calcul. Fenêtres de TEST = jamais utilisées pour la carte : 2021-01 (F1), 2021-03 (F2), 2021-12 (F3),
2023-11/12 (F7), 2025-02-05/21 (F9).
  T1 (TEMPS) : émission journalière totale du « complexe de Bodélé » (15,5–18 N ; 14,5–19,5 E) contre AOD MODIS Deep Blue du jour
     (moyenne Terra + Aqua) dans la boîte en aval (14,5–16,5 N ; 12–15,5 E). Spearman sur les jours de test.
     Prédiction : les trois cartes proches (même vent) ; la nôtre ≥ les autres.
  T2 (ESPACE) : sur F1, F2, F3 (SEVIRI toutes les 3 h, 09 et 12 UTC), fréquence de poussière par case de 1° (10–23 N ; 3–26 E)
     contre émission moyenne prévue par case sur les mêmes jours. Spearman entre cases.
     Prédiction : la nôtre > GOCART > AFWA (AFWA met le maximum au Djourab).
  T3 (FAYA, dans la boîte du Djourab) : jours de poussière à Faya = visibilité minimale 06–15 UTC < 5 km ; émission prévue dans la boîte
     du Djourab (17,8–20 N ; 17–21 E) ; aire sous la courbe ROC (AUC) sur tous les jours avec ERA5 (9 fenêtres).
     Lecture prévue : si le Djourab émet vraiment, AFWA doit avoir une AUC nettement plus haute que la nôtre ; si les AUC sont proches,
     la poussière de Faya vient d'ailleurs (transport) et le vent seul suffit à « prévoir » Faya.
  Limites : la poussière vue (MODIS, SEVIRI) inclut le transport ; ERA5 lisse le vent ; peu de jours (~60 de test).
  schema_hors_ligne.py  ->  synthese/schema_hors_ligne.txt, synthese/fig_schema_hors_ligne.png
"""
import glob, re, sys
from pathlib import Path
import numpy as np, pandas as pd, netCDF4, eccodes
from PIL import Image
from scipy.spatial import cKDTree
from scipy.stats import spearmanr
from sklearn.metrics import roc_auc_score
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap

B = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(B / "scripts")); import modis_gibs
UT = 9.2
COMPLEXE = (15.5, 18.0, 14.5, 19.5); AVAL_BOX = (14.5, 16.5, 12.0, 15.5); DJOURAB = (17.8, 20.0, 17.0, 21.0)
TEST = {"F1": ("2021-01-06", "2021-01-19"), "F2": ("2021-03-18", "2021-03-31"), "F3": ("2021-12-19", "2022-01-01"),
        "F7": ("2023-12-03", "2023-12-16"), "F9": ("2025-02-08", "2025-02-21")}
TOUTES = dict(TEST, F4=("2022-03-15", "2022-03-28"), F5=("2022-12-09", "2022-12-22"), F6=("2023-02-08", "2023-02-21"),
              F8=("2024-01-24", "2024-02-06"), F10=("2025-02-25", "2025-03-10"))

# --- ERA5 (U10, swvl1), grille 0,25°
champs = {}
with open(B / "era5/era5_sfc_fenetres.grib", "rb") as f:
    while True:
        g = eccodes.codes_grib_new_from_file(f)
        if g is None: break
        nm = eccodes.codes_get(g, "shortName")
        if nm in ("10u", "10v", "swvl1"):
            t = pd.Timestamp(str(eccodes.codes_get(g, "dataDate")) + f"{eccodes.codes_get(g, 'dataTime'):04d}")
            champs[(nm, t)] = eccodes.codes_get_values(g).reshape(eccodes.codes_get(g, "Nj"), eccodes.codes_get(g, "Ni"))
        eccodes.codes_release(g)
elat, elon = np.linspace(28, 0, 113), np.linspace(0, 32, 129); ELA, ELO = np.meshgrid(elat, elon, indexing="ij")
dom = (ELA >= 10) & (ELA < 23) & (ELO >= 3) & (ELO < 26)
temps = sorted({t for (n, t) in champs if n == "10u" and ("10v", t) in champs and ("swvl1", t) in champs})

# --- cartes des sources sur la grille ERA5
freq = np.load(B / "synthese/carte_sources_1deg_A5fen.npy")                       # 13 × 23 cases (10–23 N, 3–26 E)
iy = np.clip((ELA - 10).astype(int), 0, 12); ix = np.clip((ELO - 3).astype(int), 0, 22)
S_nous = np.where(dom, np.nan_to_num(freq[iy, ix]), 0.0)
with netCDF4.Dataset(B / "runs_v3/2020-21_poussiere/wps/geo_em.d01.nc") as d:
    gl, go = np.asarray(d["XLAT_M"][0]), np.asarray(d["XLONG_M"][0])
    erod = np.asarray(d["EROD"][0]).sum(0); argile = np.asarray(d["CLAYFRAC"][0])
_, k = cKDTree(np.c_[gl.ravel(), go.ravel()]).query(np.c_[ELA.ravel(), ELO.ravel()])
E_ = erod.ravel()[k].reshape(ELA.shape); A_ = argile.ravel()[k].reshape(ELA.shape)
S_gocart = np.where(dom, E_, 0.0)
S_afwa = np.where(dom, E_ * 10 ** (13.6 * np.minimum(A_, 0.2) - 6), 0.0)
CARTES = {"ours (SEVIRI onsets)": S_nous, "AFWA (EROD × β(clay))": S_afwa, "GOCART (EROD)": S_gocart}
for n in CARTES:
    s = CARTES[n]; CARTES[n] = s / s[s > 0].mean()


def flux(U):
    return np.where(U > UT, U ** 3 * (1 + UT / U) * (1 - (UT / np.maximum(U, 1e-6)) ** 2), 0.0)


# --- émission journalière (somme des pas de 3 h) par carte, cumulée par boîte, et moyenne par case de 1°
boite = lambda b: (ELA >= b[0]) & (ELA <= b[1]) & (ELO >= b[2]) & (ELO <= b[3])
mC, mD = boite(COMPLEXE), boite(DJOURAB)
jour_E = {n: {} for n in CARTES}; cumul_case = {n: {} for n in CARTES}
for t in temps:
    Q = flux(np.hypot(champs[("10u", t)], champs[("10v", t)])); Q[champs[("swvl1", t)] > 0.10] = 0
    for n, S in CARTES.items():
        e = S * Q; j = t.normalize()
        c, dj = jour_E[n].get(j, (0.0, 0.0)); jour_E[n][j] = (c + e[mC].sum(), dj + e[mD].sum())
        cumul_case[n][j] = cumul_case[n].get(j, 0) + e
JE = {n: pd.DataFrame(v, index=["complexe", "djourab"]).T.sort_index() for n, v in jour_E.items()}


def dans_fen(j, fen):
    return any(pd.Timestamp(a) <= j <= pd.Timestamp(b) for a, b in fen.values())


# --- T1 : MODIS en aval du complexe de Bodélé
tab = modis_gibs.table(); aod = {}
for f in sorted(glob.glob(str(B / "donnees/modis/*_DB_*.png"))):
    j = pd.Timestamp(re.search(r"(\d{4}-\d{2}-\d{2})", f).group(1))
    if not dans_fen(j, TEST): continue
    a, la, lo, _, _ = modis_gibs.lire(f, tab)
    LA2, LO2 = np.meshgrid(la, lo, indexing="ij"); m = (LA2 >= AVAL_BOX[0]) & (LA2 <= AVAL_BOX[1]) & (LO2 >= AVAL_BOX[2]) & (LO2 <= AVAL_BOX[3])
    if np.isfinite(a[m]).sum() >= 50: aod.setdefault(j, []).append(np.nanmean(a[m]))
AOD = pd.Series({j: np.mean(v) for j, v in aod.items()}).sort_index()
T1 = {}
for n in CARTES:
    x = JE[n].complexe.reindex(AOD.index); ok = x.notna()
    T1[n] = (spearmanr(x[ok], AOD[ok]).statistic, int(ok.sum()))

# --- T2 : SEVIRI 3 h (09, 12 UTC) F1–F3 : fréquence de poussière par case de 1°
nd = np.zeros((13, 23)); nc = np.zeros((13, 23)); jours_T2 = set()
for f in sorted(glob.glob(str(B / "donnees/seviri/dust_*.png"))):
    nm = Path(f).name; j = pd.Timestamp(nm[5:15]); h = int(nm[16:18])
    if h not in (9, 12) or not dans_fen(j, {k: TEST[k] for k in ("F1", "F2", "F3")}): continue
    try: a = np.asarray(Image.open(f).convert("RGB")).astype(int)
    except OSError: continue
    R, G, Bl = a[..., 0], a[..., 1], a[..., 2]; nuage = Bl < 120; dust = (R - G >= 70) & (R >= 160) & (Bl >= 150) & ~nuage
    Hh, Ww = R.shape; sl = 25 - (np.arange(Hh) + 0.5) * 22 / Hh; so = 3 + (np.arange(Ww) + 0.5) * 26 / Ww
    SLA, SLO = np.meshgrid(sl, so, indexing="ij"); m = (SLA >= 10) & (SLA < 23) & (SLO >= 3) & (SLO < 26) & ~nuage
    cy, cx = (SLA[m] - 10).astype(int), (SLO[m] - 3).astype(int)
    np.add.at(nc, (cy, cx), 1); np.add.at(nd, (cy, cx), dust[m]); jours_T2.add(j)
fq = np.where(nc > 200, nd / np.maximum(nc, 1), np.nan)
T2 = {}; EM = {}
for n in CARTES:
    em = sum(v for j, v in cumul_case[n].items() if j in jours_T2)
    s = np.zeros((13, 23)); np.add.at(s, ((ELA[dom] - 10).astype(int), (ELO[dom] - 3).astype(int)), em[dom]); EM[n] = s
    ok = np.isfinite(fq); T2[n] = spearmanr(s[ok], fq[ok]).statistic

# --- T3 : Faya
vis = []
for f in sorted(glob.glob(str(B / "donnees/isd/isd_faya_*.csv"))):
    d = pd.read_csv(f, usecols=["DATE", "VIS"], dtype=str); d["t"] = pd.to_datetime(d.DATE)
    d["vis"] = pd.to_numeric(d.VIS.str.split(",").str[0], errors="coerce"); d.loc[d.vis >= 999999, "vis"] = np.nan
    vis.append(d[d.t.dt.hour.between(6, 15)][["t", "vis"]])
V = pd.concat(vis).dropna().drop_duplicates("t"); Vj = V.groupby(V.t.dt.normalize()).vis.min()
T3 = {}
for n in CARTES:
    x = JE[n].djourab; jj = Vj.index.intersection(x.index); jj = [j for j in jj if dans_fen(j, TOUTES)]
    y = (Vj[jj] < 5000).astype(int)
    T3[n] = (roc_auc_score(y, x[jj]) if 0 < y.sum() < len(y) else np.nan, int(y.sum()), len(jj))
xw = pd.Series({j: max(np.hypot(champs[("10u", t)], champs[("10v", t)])[mD].max() for t in temps if t.normalize() == j) for j in JE["GOCART (EROD)"].index})
jj = [j for j in Vj.index.intersection(xw.index) if dans_fen(j, TOUTES)]; y = (Vj[jj] < 5000).astype(int)
auc_vent = roc_auc_score(y, xw[jj])

L = [f"Étape 4 — schéma hors ligne, trois cartes des sources, même vent ERA5 et même loi (Ut = {UT} m/s) — {pd.Timestamp.now():%d/%m/%Y}",
     "Part de l'émission totale par région (toutes fenêtres) :"]
for n, S in CARTES.items():
    tot = sum(v.sum() for v in cumul_case[n].values()); f_ = lambda b: 100 * sum(v[boite(b)].sum() for v in cumul_case[n].values()) / tot
    L.append(f"  {n:24s} complexe de Bodélé {f_(COMPLEXE):5.1f} % ; Djourab {f_(DJOURAB):5.1f} %")
L.append(f"\nT1 (temps, jours de test) : Spearman émission du complexe / AOD MODIS en aval ({AVAL_BOX}) :")
for n, (r, nn) in T1.items(): L.append(f"  {n:24s} r = {r:+.2f} ({nn} jours)")
L.append(f"\nT2 (espace, F1–F3, {len(jours_T2)} jours, {int(np.isfinite(fq).sum())} cases) : Spearman émission par case / fréquence SEVIRI 09+12 UTC :")
for n, r in T2.items(): L.append(f"  {n:24s} r = {r:+.2f}")
L.append(f"\nT3 (Faya, visibilité min 06–15 UTC < 5 km) : AUC de l'émission prévue dans la boîte du Djourab :")
for n, (a_, ny, nn) in T3.items(): L.append(f"  {n:24s} AUC = {a_:.2f} ({ny} jours de poussière sur {nn})")
L.append(f"  repère : AUC du vent ERA5 maximum seul dans la boîte du Djourab = {auc_vent:.2f}")
txt = "\n".join(L); print(txt); (B / "synthese/schema_hors_ligne.txt").write_text(txt + "\n")

# --- figure : trois cartes d'émission moyenne (F1–F3), carte SEVIRI observée, T1 et T3
fig = plt.figure(figsize=(24, 11)); gs = fig.add_gridspec(2, 4, hspace=0.3, wspace=0.35, height_ratios=[1.15, 1])
ext = np.arange(3, 27), np.arange(10, 24)
def carte(ax, z, titre, lab):
    zmax = np.nanmax(z); pas = zmax / 4; cm = ListedColormap(plt.get_cmap("Oranges")(np.linspace(0.3, 0.95, 3)))
    p = ax.pcolormesh(ext[0], ext[1], np.ma.masked_less(z, pas), cmap=cm, norm=BoundaryNorm([pas, 2 * pas, 3 * pas, zmax], cm.N))
    fig.colorbar(p, ax=ax, shrink=0.75, label=lab, format="%.2g")
    for b, n in ((COMPLEXE, "Bodélé complex"), (DJOURAB, "Djourab")):
        ax.add_patch(plt.Rectangle((b[2], b[0]), b[3] - b[2], b[1] - b[0], fill=False, ec="k", lw=0.8, ls="--")); ax.text(b[2], b[1] + 0.2, n, fontsize=7.5)
    ax.plot(15.05, 12.13, "k*", ms=8); ax.plot(19.11, 17.92, "k^", ms=6); ax.set(xlim=(3, 26), ylim=(10, 23), aspect="equal", title=titre)
for i, (n, r) in enumerate(T2.items()):
    carte(fig.add_subplot(gs[0, i]), EM[n] / np.nanmax(EM[n]), f"Predicted: {n.split(' (')[0]}\n({n.split(' (')[1][:-1]}; Spearman {r:+.2f})", "relative emission")
carte(fig.add_subplot(gs[0, 3]), fq, "Observed: SEVIRI dust frequency\n(09+12 UTC, held-out F1–F3)", "fraction of clear pixels")
a = fig.add_subplot(gs[1, :2]); cols = ("#d4531a", "#2c5d8f", "#7a7a7a")
for (n, (r, _)), c in zip(T1.items(), cols):
    x = JE[n].complexe.reindex(AOD.index); a.plot(range(len(AOD)), x / x.max(), "-", color=c, lw=1.4, label=f"{n} (Spearman {r:+.2f})")
a.plot(range(len(AOD)), AOD / AOD.max(), "ko", ms=4, label="MODIS AOD downwind (observed)")
a.set(xlabel="test days (5 held-out windows, end to end)", ylabel="relative value", title="Day to day: emission of the Bodélé complex vs MODIS AOD downwind")
a.legend(fontsize=8, frameon=False); a.spines[["top", "right"]].set_visible(False)
b = fig.add_subplot(gs[1, 2:]); nm = list(T3) + ["ERA5 wind alone"]; vals = [T3[n][0] for n in T3] + [auc_vent]
b.barh(range(len(nm)), vals, color=list(cols) + ["#bbbbbb"]); b.axvline(0.5, color="k", lw=0.8, ls=":")
b.set_yticks([])
for i_, (n_, v_) in enumerate(zip(nm, vals)): b.text(0.31, i_, f"{n_}: AUC {v_:.2f}", va="center", fontsize=9, color="white" if i_ < 3 else "k"); b.set(xlim=(0.3, 1), xlabel="AUC (0.5 = no skill)", title="Faya (inside the Djourab box): predicting dust days (visibility < 5 km)")
b.spines[["top", "right"]].set_visible(False)
out = B / "synthese/fig_schema_hors_ligne_v2.png"; fig.savefig(out, dpi=100, bbox_inches="tight"); print(out)
