"""Étape 3 du schéma d'émission maison : carte des sources et seuil de vent, tirés des débuts de soulèvement de JOUR — 10/12/2026.
Entrées : synthese/debuts_soulevement_saisons.csv (débuts gardés, 5 fenêtres : F5 propre + F4, F6, F8, F10 poussière),
          images SEVIRI horaires de ces fenêtres (pour compter les heures où chaque case était visible),
          ERA5 U10 toutes les 3 h (era5_sfc_fenetres.grib, fichier complet ; avant le 10/12 : .part interrompu sans le 3–11/01/2021), carte SEVIRI existante (synthese/poids_erod_seviri_d01.npy).

Règles écrites AVANT le calcul (décision de l'auteur du 10/12 : débuts de jour seulement, 06–16 UTC) :
  Cases de 1° × 1°, 10–23 N, 3–26 E.
  (1) Carte des sources : fréquence = nombre de débuts de jour dans la case / nombre d'« occasions » × 100.
      Une occasion = une image de jour (06–16 UTC) précédée d'une image 1 h avant, où au moins 50 % des pixels non exclus
      (relief > 800 m) de la case étaient clairs à t − 1 h (c'est la condition pour qu'un début y soit détectable).
      Case retenue si ≥ 50 occasions ; « case source » = ≥ 3 débuts ET fréquence dans les 10 % les plus hautes des cases retenues.
  (2) Seuil de vent : aux heures ERA5 de jour (06, 09, 12, 15 UTC), pour chaque case et chaque jour :
      événement = au moins un début dans la case entre h − 1 et h + 1 (bornés à 06–16 UTC) ;
      observable = au moins une occasion dans ce même créneau (sinon la case-heure est ignorée) ;
      vent = U10 ERA5 MAXIMUM des points ERA5 (0,25°) de la case (la source peut n'occuper qu'une partie de la case).
      Courbe P(événement | vent) ajustée par une logistique à 3 paramètres (Pmax, U0, s) au maximum de vraisemblance (binomiale) ;
      SEUIL = U0 − 2 s (début de la montée, P ≈ 12 % de Pmax) ; incertitude par bootstrap sur les jours (200 tirages).
      Groupes : (a) boîte Bodélé (16,3–17,7 N ; 16,5–19 E, définie avant) ; (b) toutes les cases sources réunies.
      Ajouté APRÈS avoir vu l'étape 2b (signalé comme tel) : (c) bordure SO de Bodélé, 15,5–17,5 N ; 14,5–16,5 E.
  (3) Comparaison avec la carte SEVIRI existante (poids d'érodabilité du projet N'Djamena, présence de poussière à 09 UTC,
      grille WRF d01) moyennée sur les mêmes cases : corrélation de rang de Spearman sur les cases retenues.
  Prédictions : P1 la fréquence maximale est à Bodélé ou sur sa bordure SO ; le Djourab est en dessous de la médiane des cases retenues ;
                P2 seuil de Bodélé (U10 ERA5) entre 6 et 9 m/s ; P3 Spearman > 0,4 avec la carte SEVIRI existante.
  Limites : 5 fenêtres (~85 jours) ; débuts cachés quand l'air est déjà poussiéreux (sous-compte des grands épisodes) ;
            ERA5 lisse le vent (seuil « ERA5 », pas physique) ; débuts de nuit exclus.
  carte_sources_seuils.py  ->  synthese/carte_sources_seuils.txt, .csv, synthese/carte_sources_1deg.npy, synthese/fig_carte_sources_seuils.png
"""
import glob
from pathlib import Path
import numpy as np, pandas as pd, netCDF4, eccodes
from PIL import Image
from scipy.interpolate import RegularGridInterpolator
from scipy.optimize import minimize
from scipy.stats import spearmanr
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap

B = Path(__file__).resolve().parents[1]
LAT0, LAT1, LON0, LON1 = 10, 23, 3, 26
NY, NX = LAT1 - LAT0, LON1 - LON0
FEN = {"F5": ("2022-12-06", "2022-12-23"), "F4": ("2022-03-12", "2022-03-29"), "F6": ("2023-02-05", "2023-02-22"),
       "F8": ("2024-01-21", "2024-02-07"), "F10": ("2025-02-22", "2025-03-11")}
# Jeu (variable d'environnement JEU) : A = 5 fenêtres ci-dessus (défaut) ; B = F1, F2, F3, F7, F9 (images de jour) ; AB = les 10 (10/12/2026)
import os
JEU = os.environ.get("JEU", "A"); SUF = "" if JEU == "A" else f"_{JEU}"
FEN_B = {"F1": ("2021-01-03", "2021-01-20"), "F2": ("2021-03-15", "2021-04-01"), "F3": ("2021-12-16", "2022-01-02"),
         "F7": ("2023-11-30", "2023-12-17"), "F9": ("2025-02-05", "2025-02-21")}
FEN = {"A": FEN, "B": FEN_B, "AB": {**FEN, **FEN_B}}[JEU]
BODELE = (16.3, 17.7, 16.5, 19.0); BORD_SO = (15.5, 17.5, 14.5, 16.5); DJOURAB = (17.8, 20.0, 17.0, 21.0)


def dans(lat, lon, b):
    return (b[0] <= lat) & (lat <= b[1]) & (b[2] <= lon) & (lon <= b[3])


# --- débuts de jour
A = pd.concat([pd.read_csv(B / f"synthese/debuts_soulevement_saisons{x}.csv", parse_dates=["t"]) for x in {"A": [""], "B": ["_B"], "AB": ["", "_B"]}[JEU]])
J = A[A.garde & A.heure_utc.between(6, 16) & (A.lat >= LAT0) & (A.lat < LAT1) & (A.lon >= LON0) & (A.lon < LON1)].copy()
J["iy"] = (J.lat - LAT0).astype(int); J["ix"] = (J.lon - LON0).astype(int)

# --- grille des pixels SEVIRI, relief, numéro de case de chaque pixel
H, W = 660, 780
lat = 25 - (np.arange(H) + 0.5) * 22 / H; lon = 3 + (np.arange(W) + 0.5) * 26 / W
LA, LO = np.meshgrid(lat, lon, indexing="ij")
with netCDF4.Dataset(B / "runs_v3/2020-21_poussiere/wps/geo_em.d01.nc") as d:
    gl, go, hz = np.asarray(d["XLAT_M"][0]), np.asarray(d["XLONG_M"][0]), np.asarray(d["HGT_M"][0])
relief = RegularGridInterpolator((gl[:, 0], go[0, :]), hz, bounds_error=False, fill_value=0)((LA, LO)) > 800
cy = np.floor(LA - LAT0).astype(int); cx = np.floor(LO - LON0).astype(int)
ok = (cy >= 0) & (cy < NY) & (cx >= 0) & (cx < NX) & ~relief
case = np.where(ok, cy * NX + cx, -1).ravel()
npix = np.bincount(case[case >= 0], minlength=NY * NX)

# --- occasions : pour chaque image de jour t (avec t − 1 h), cases claires à ≥ 50 % à t − 1 h
occ = {}   # (t, iy, ix) -> True
for nom, (d0, d1) in FEN.items():
    jours = {f"{d:%Y-%m-%d}" for d in pd.date_range(d0, d1)}
    fich = sorted(f for f in glob.glob(str(B / "donnees/seviri/dust_*.png")) if Path(f).name[5:15] in jours)
    clair = {}
    for f in fich:
        n = Path(f).name; t = pd.Timestamp(n[5:15] + " " + n[16:18] + ":00")
        if not (5 <= t.hour <= 15): continue          # on n'a besoin que des images t − 1 h pour t = 06–16 UTC
        try: a = np.asarray(Image.open(f).convert("RGB"))[..., 2].astype(int)
        except OSError: continue
        c = (a >= 120).ravel()
        clair[t] = np.bincount(case[(case >= 0) & c], minlength=NY * NX) / np.maximum(npix, 1)
    for tm1, fr in clair.items():
        t = tm1 + pd.Timedelta(hours=1)
        if not (6 <= t.hour <= 16): continue
        tf = Path(str(B / f"donnees/seviri/dust_{t:%Y-%m-%d_%H}.png"))
        if not tf.exists(): continue
        for k in np.where((fr >= 0.5) & (npix > 0))[0]:
            occ[(t, k // NX, k % NX)] = True
O = pd.DataFrame(list(occ.keys()), columns=["t", "iy", "ix"])
n_occ = O.groupby(["iy", "ix"]).size().unstack(fill_value=0).reindex(index=range(NY), columns=range(NX), fill_value=0).values
n_deb = J.groupby(["iy", "ix"]).size().unstack(fill_value=0).reindex(index=range(NY), columns=range(NX), fill_value=0).values
retenue = n_occ >= 50
freq = np.where(retenue, 100.0 * n_deb / np.maximum(n_occ, 1), np.nan)
clat = LAT0 + np.arange(NY) + 0.5; clon = LON0 + np.arange(NX) + 0.5
CLA, CLO = np.meshgrid(clat, clon, indexing="ij")
p90 = np.nanpercentile(freq[retenue], 90)
source = retenue & (n_deb >= 3) & (freq >= p90)
np.save(B / f"synthese/carte_sources_1deg{SUF}.npy", freq)

# --- ERA5 : U10 maximum par case, aux heures de jour
tmp = {}
with open(B / "era5/era5_sfc_fenetres.grib", "rb") as f:
    while True:
        g = eccodes.codes_grib_new_from_file(f)
        if g is None: break
        nm = eccodes.codes_get(g, "shortName")
        if nm in ("10u", "10v"):
            t = pd.Timestamp(str(eccodes.codes_get(g, "dataDate")) + f"{eccodes.codes_get(g, 'dataTime'):04d}")
            if t.hour in (6, 9, 12, 15):
                tmp[(nm, t)] = eccodes.codes_get_values(g).reshape(eccodes.codes_get(g, "Nj"), eccodes.codes_get(g, "Ni"))
        eccodes.codes_release(g)
elat, elon = np.linspace(28, 0, 113), np.linspace(0, 32, 129)
ey = np.floor(elat - LAT0).astype(int); ex = np.floor(elon - LON0).astype(int)
EY, EX = np.meshgrid(ey, ex, indexing="ij"); eok = (EY >= 0) & (EY < NY) & (EX >= 0) & (EX < NX)
ecase = np.where(eok, EY * NX + EX, -1)


def umax_case(U):
    out = np.full(NY * NX, -np.inf)
    np.maximum.at(out, ecase[eok], U[eok]); return out


rows = []
occ_set = set(occ.keys()); deb_set = set(zip(J.t, J.iy, J.ix))
dates_fen = set()
for d0, d1 in FEN.values(): dates_fen |= set(pd.date_range(d0, d1).date)
for (nm, t) in list(tmp):
    if nm != "10u" or ("10v", t) not in tmp or t.date() not in dates_fen: continue
    um = umax_case(np.hypot(tmp[("10u", t)], tmp[("10v", t)]))
    cren = [t + pd.Timedelta(hours=dh) for dh in (-1, 0, 1) if 6 <= (t + pd.Timedelta(hours=dh)).hour <= 16]
    for k in range(NY * NX):
        iy, ix = divmod(k, NX)
        if not any((c, iy, ix) in occ_set for c in cren): continue
        rows.append({"t": t, "jour": t.normalize(), "iy": iy, "ix": ix, "U": um[k],
                     "ev": int(any((c, iy, ix) in deb_set for c in cren))})
P = pd.DataFrame(rows)
P["lat"] = LAT0 + P.iy + 0.5; P["lon"] = LON0 + P.ix + 0.5
P.to_csv(B / f"synthese/cases_heures_vent{SUF}.csv", index=False, float_format="%.3f")   # pour seuil_djourab.py (10/12/2026)


def ajuste(u, e):
    def nll(p):
        pm = 1 / (1 + np.exp(-p[0])); s = np.exp(p[2])
        q = np.clip(pm / (1 + np.exp(-(u - p[1]) / s)), 1e-9, 1 - 1e-9)
        return -(e * np.log(q) + (1 - e) * np.log(1 - q)).sum()
    best = None
    for u0 in (6, 8, 10, 12):
        r = minimize(nll, [0.0, u0, 0.0], method="Nelder-Mead", options={"maxiter": 4000, "xatol": 1e-4, "fatol": 1e-6})
        if best is None or r.fun < best.fun: best = r
    pm, u0, s = 1 / (1 + np.exp(-best.x[0])), best.x[1], np.exp(best.x[2])
    return pm, u0, s, u0 - 2 * s


groupes = {"Bodélé (boîte définie avant)": dans(P.lat, P.lon, BODELE),
           "toutes les cases sources": pd.Series(source[P.iy, P.ix], index=P.index),
           "bordure SO de Bodélé (définie après 2b)": dans(P.lat, P.lon, BORD_SO)}
rng = np.random.default_rng(1); res = {}
for g, m in groupes.items():
    S = P[m]; jours = S.jour.unique()
    pm, u0, s, ut = ajuste(S.U.values, S.ev.values)
    bs = []
    for _ in range(200):
        tir = rng.choice(jours, len(jours)); Sb = pd.concat([S[S.jour == j] for j in tir])
        if Sb.ev.sum() >= 3: bs.append(ajuste(Sb.U.values, Sb.ev.values)[3])
    res[g] = dict(n=len(S), nev=int(S.ev.sum()), pm=pm, u0=u0, s=s, ut=ut, lo=np.percentile(bs, 5), hi=np.percentile(bs, 95),
                  u10=np.percentile(S.U[S.ev == 1], 10) if S.ev.sum() else np.nan)

# --- comparaison avec la carte SEVIRI existante (grille WRF d01 → cases de 1°)
w = np.load(B / "synthese/poids_erod_seviri_d01.npy")
wy = np.floor(gl - LAT0).astype(int); wx = np.floor(go - LON0).astype(int); wok = (wy >= 0) & (wy < NY) & (wx >= 0) & (wx < NX)
ws = np.bincount((wy * NX + wx)[wok], weights=w[wok], minlength=NY * NX); wn = np.bincount((wy * NX + wx)[wok], minlength=NY * NX)
wcase = (ws / np.maximum(wn, 1)).reshape(NY, NX); wcase[wn.reshape(NY, NX) == 0] = np.nan
mm = retenue & np.isfinite(wcase)
rho, pval = spearmanr(freq[mm], wcase[mm])

# --- texte
k = np.nanargmax(freq); iy, ix = divmod(k, NX)
dj = retenue & dans(CLA, CLO, DJOURAB); med = np.nanmedian(freq[retenue])
L = [f"Étape 3 — carte des sources et seuils (débuts de JOUR, {len(FEN)} fenêtres, jeu {JEU}) — {pd.Timestamp.now():%d/%m/%Y}",
     f"Débuts de jour utilisés : {len(J)} ; cases retenues (≥ 50 occasions) : {retenue.sum()} / {NY * NX} ; occasions médianes par case : {np.median(n_occ[retenue]):.0f}",
     f"Fréquence (débuts / 100 occasions) : médiane {med:.2f}, 90e centile {p90:.2f}, max {np.nanmax(freq):.2f} à {clat[iy]:.1f} N {clon[ix]:.1f} E",
     "Cases sources (≥ 3 débuts et fréquence ≥ 90e centile) : " + ", ".join(f"{clat[a]:.1f}N {clon[b]:.1f}E ({freq[a, b]:.2f}, {n_deb[a, b]} débuts)"
                                                              for a, b in zip(*np.where(source))),
     f"P1 : maximum {'dans' if dans(clat[iy], clon[ix], (15.5, 17.7, 14.5, 19.0)) else 'HORS de'} Bodélé + bordure SO ; Djourab : fréquence moyenne "
     f"{np.nanmean(freq[dj]):.2f} contre médiane {med:.2f} ({'en dessous' if np.nanmean(freq[dj]) < med else 'AU-DESSUS'})",
     "", "Seuils de vent (U10 ERA5 maximum de la case ; logistique P = Pmax / (1 + exp(−(U − U0)/s)) ; seuil = U0 − 2 s ; IC 90 % bootstrap jours) :"]
for g, r in res.items():
    L.append(f"  {g:42s} {r['n']:5d} cases-heures, {r['nev']:4d} avec début ; Pmax {r['pm']:.2f}, U0 {r['u0']:.1f}, s {r['s']:.2f} → "
             f"SEUIL {r['ut']:.1f} m/s [{r['lo']:.1f}–{r['hi']:.1f}] ; 10e centile du vent aux débuts {r['u10']:.1f} m/s")
L.append(f"P2 : seuil Bodélé {res['Bodélé (boîte définie avant)']['ut']:.1f} m/s (prédit 6–9)")
L.append(f"P3 : Spearman fréquence / carte SEVIRI existante = {rho:.2f} (p = {pval:.1g}, {mm.sum()} cases ; prédit > 0,4)")
dans_occ = np.mean([(t_, a_, b_) in occ for t_, a_, b_ in zip(J.t, J.iy, J.ix)])   # audit 10/12 : cohérence numérateur / dénominateur
L.append(f"Contrôle : part des débuts dont la case-heure compte parmi les occasions (case claire à ≥ 50 % une heure avant) : {100 * dans_occ:.0f} %")
txt = "\n".join(L); print(txt); (B / f"synthese/carte_sources_seuils{SUF}.txt").write_text(txt + "\n")
pd.DataFrame({"lat": CLA.ravel(), "lon": CLO.ravel(), "occasions": n_occ.ravel(), "debuts": n_deb.ravel(), "frequence": freq.ravel(),
              "source": source.ravel(), "poids_seviri_existant": wcase.ravel()}).to_csv(B / f"synthese/carte_sources_seuils{SUF}.csv", index=False, float_format="%.4g")

# --- figure
fig = plt.figure(figsize=(19, 5.8)); gs = fig.add_gridspec(1, 3, width_ratios=[1.35, 1.35, 1], wspace=0.25)
ext = (LON0, LON1, LAT0, LAT1)


def carte(ax, z, titre, lab):
    zmax = np.nanmax(z); pas = zmax / 4; bornes = [pas, 2 * pas, 3 * pas, zmax]
    cm = ListedColormap(plt.get_cmap("Oranges")(np.linspace(0.3, 0.95, 3)))
    p = ax.pcolormesh(np.arange(LON0, LON1 + 1), np.arange(LAT0, LAT1 + 1), np.ma.masked_less(z, pas), cmap=cm, norm=BoundaryNorm(bornes, cm.N))
    fig.colorbar(p, ax=ax, shrink=0.8, label=lab, format="%.2g")
    ax.contour(LO, LA, relief.astype(float), levels=[0.5], colors="0.55", linewidths=0.6)
    for b, n in ((BODELE, "Bodélé"), (DJOURAB, "north of Faya")):
        ax.add_patch(plt.Rectangle((b[2], b[0]), b[3] - b[2], b[1] - b[0], fill=False, ec="k", lw=0.8, ls="--")); ax.text(b[3] + 0.1, b[1] - 0.1, n, fontsize=8, va="top")
    ax.plot(15.05, 12.13, "k*", ms=9); ax.set(xlim=ext[:2], ylim=ext[2:], aspect="equal", title=titre)


carte(fig.add_subplot(gs[0]), freq, f"Our source map: daytime dust onsets\nper 100 clear daytime hours (1° cells, {len(FEN)} windows)", "onsets per 100 clear hours")
a2 = fig.add_subplot(gs[1]); carte(a2, wcase, f"Previous SEVIRI map (dust presence at 09 UTC)\nSpearman with our map: {rho:.2f}", "erodibility weight (mean per cell)")
c = fig.add_subplot(gs[2]); u = np.linspace(0, 16, 200)
for (g, r), col in zip(res.items(), ("#d4531a", "#2c5d8f", "#7a7a7a")):
    S = P[groupes[g]]; bins = np.arange(0, 17, 2); idx = np.digitize(S.U, bins)
    fr = [S.ev[idx == i].mean() if (idx == i).sum() >= 10 else np.nan for i in range(1, len(bins))]
    lab = {"Bodélé (boîte définie avant)": "Bodélé", "toutes les cases sources": "all source cells",
           "bordure SO de Bodélé (définie après 2b)": "SW edge of Bodélé\n(defined after step 2b)"}[g]
    c.plot(bins[:-1] + 1, fr, "o", color=col, ms=5)
    c.plot(u, r["pm"] / (1 + np.exp(-(u - r["u0"]) / r["s"])), "-", color=col, lw=1.6, label=f"{lab}: threshold {r['ut']:.1f} m/s")
    c.axvline(r["ut"], color=col, ls=":", lw=1)
c.set(xlabel="ERA5 10 m wind, maximum in the cell (m/s)", ylabel="probability of a dust onset (within ±1 h)",
      title="Wind threshold: S-curves (dots: 2 m/s bins; line: fit)\nthreshold = start of the rise (U0 − 2s)")
c.legend(fontsize=8, frameon=False, loc="upper left"); c.spines[["top", "right"]].set_visible(False)
out = B / f"synthese/fig_carte_sources_seuils{SUF}.png"; fig.savefig(out, dpi=105, bbox_inches="tight"); print(out)
