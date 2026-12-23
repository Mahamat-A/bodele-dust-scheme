"""Étape 2b du schéma d'émission maison : la détection des débuts de soulèvement (debuts_soulevement.py, réglée sur F5)
tient-elle sur d'autres saisons ? — 10/12/2026.
Données : SEVIRI Dust RGB horaire (EUMETView) de F5 (propre, 12/2022) et de 4 fenêtres « poussière » de 4 saisons :
F4 (03/2022), F6 (02/2023), F8 (01–02/2024), F10 (02–03/2025), de la mise en route au lendemain de la fin ;
ERA5 toutes les 3 h (era5_sfc_fenetres.grib, fichier complet ; avant le 10/12 : .part interrompu sans le 3–11/01/2021, déjà sur le disque).

Règles écrites AVANT le calcul (identiques à debuts_soulevement.py, sauf le masque des faux signaux fixes) :
  - masque poussière, poussière nouvelle (rayon 15 px, pixel clair à t − 1 h), groupe ≥ 9 px, relief > 800 m exclu,
    vent ERA5 U10 le plus proche (± 1,5 h) : inchangés ;
  - règle de nuit inchangée : début 17–05 UTC gardé seulement si, à 07 UTC suivant, > 5 % des pixels clairs non exclus
    dans un rayon de 50 km par heure écoulée (≤ 400 km) sont classés poussière ;
  - faux signaux fixes : pixels classés poussière sur plus de 30 % de leurs images claires, calculé sur les 5 fenêtres RÉUNIES
    (sur une seule fenêtre poussiéreuse, une vraie source très active pourrait être prise pour un faux signal).
    Contrôle prévu : si plus de 10 % de la boîte de Bodélé est exclue, le masque cache de vraies sources → on le recalcule
    sur F5 seule (fenêtre propre) et on le signale.
  Prédictions (les mêmes que pour F5) : P1 la plupart des débuts gardés sont à Bodélé ou près, entre 06 et 11 UTC ;
    P2 au moins 70 % des débuts gardés ont U10 > 6,5 m/s ; P3 très peu de débuts au Djourab ;
    P4 (règle de nuit) : dans les fenêtres poussière, la règle de nuit garde quelques débuts nocturnes mais rejette la majorité ;
       si elle en garde beaucoup, il faut vérifier qu'ils ne sont pas des faux signaux de refroidissement.
  Limites : celles de debuts_soulevement.py ; la poussière déjà en l'air (fenêtres poussière) gêne la détection de la poussière NOUVELLE.
  debuts_soulevement_saisons.py  ->  synthese/debuts_soulevement_saisons.csv, .txt, synthese/fig_debuts_soulevement_saisons.png
"""
import glob
from pathlib import Path
import numpy as np, pandas as pd, netCDF4, eccodes
from PIL import Image
from scipy import ndimage
from scipy.interpolate import RegularGridInterpolator
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap

B = Path(__file__).resolve().parents[1]
REG = {"Bodélé": (16.3, 17.7, 16.5, 19.0), "Djourab": (17.8, 20.0, 17.0, 21.0),
       "bande du trajet": (14.1, 16.1, 16.2, 18.0), "Kanem": (13.5, 15.5, 14.5, 16.5)}
RAYON, NMIN, PERSIST = 15, 9, 0.30
FEN = {"F5 (clean, Dec 2022)": ("2022-12-06", "2022-12-23"), "F4 (dust, Mar 2022)": ("2022-03-12", "2022-03-29"),
       "F6 (dust, Feb 2023)": ("2023-02-05", "2023-02-22"), "F8 (dust, Jan–Feb 2024)": ("2024-01-21", "2024-02-07"),
       "F10 (dust, Feb–Mar 2025)": ("2025-02-22", "2025-03-11")}
# Jeu de fenêtres (variable d'environnement JEU) : A = les 5 fenêtres ci-dessus (défaut) ; B = 5 autres fenêtres, images de JOUR
# seulement (05–16 UTC), pour le test de stabilité de la carte (10/12/2026). En B, si le contrôle du masque échoue, pas de masque fixe.
import os
JEU = os.environ.get("JEU", "A"); SUF = "" if JEU == "A" else f"_{JEU}"
if JEU == "B":
    FEN = {"F1 (clean, Jan 2021)": ("2021-01-03", "2021-01-20"), "F2 (dust, Mar 2021)": ("2021-03-15", "2021-04-01"),
           "F3 (clean, Dec 2021)": ("2021-12-16", "2022-01-02"), "F7 (clean, Dec 2023)": ("2023-11-30", "2023-12-17"),
           "F9 (clean, Feb 2025)": ("2025-02-05", "2025-02-21")}


def fichiers(d0, d1):
    jours = {f"{d:%Y-%m-%d}" for d in pd.date_range(d0, d1)}
    return sorted(f for f in glob.glob(str(B / "donnees/seviri/dust_*.png")) if Path(f).name[5:15] in jours
                  and (JEU == "A" or 5 <= int(Path(f).name[16:18]) <= 16))


def lire(f):
    a = np.asarray(Image.open(f).convert("RGB")).astype(int)
    R, G, Bl = a[..., 0], a[..., 1], a[..., 2]; nuage = Bl < 120
    return (R - G >= 70) & (R >= 160) & (Bl >= 150) & ~nuage, ~nuage


# 1er passage : fréquence de poussière par pixel (5 fenêtres réunies, et F5 seule pour le contrôle)
NB = {}; H = W = None; n_tot = 0
for nom, (d0, d1) in FEN.items():
    sd = sc = None
    for f in fichiers(d0, d1):
        try: d, c = lire(f)
        except OSError: continue
        sd = d.astype(np.int32) if sd is None else sd + d; sc = c.astype(np.int32) if sc is None else sc + c
    NB[nom] = (sd, sc); n_tot += 0 if sd is None else 1
H, W = next(v[0] for v in NB.values() if v[0] is not None).shape
lat = 25 - (np.arange(H) + 0.5) * 22 / H; lon = 3 + (np.arange(W) + 0.5) * 26 / W
LA, LO = np.meshgrid(lat, lon, indexing="ij")
with netCDF4.Dataset(B / "runs_v3/2020-21_poussiere/wps/geo_em.d01.nc") as d:
    gl, go, hz = np.asarray(d["XLAT_M"][0]), np.asarray(d["XLONG_M"][0]), np.asarray(d["HGT_M"][0])
relief = RegularGridInterpolator((gl[:, 0], go[0, :]), hz, bounds_error=False, fill_value=0)((LA, LO)) > 800
sd = sum(v[0] for v in NB.values() if v[0] is not None); sc = sum(v[1] for v in NB.values() if v[1] is not None)
fixe = sd / np.maximum(sc, 1) > PERSIST
p, q, a_, b_ = REG["Bodélé"]; boite = (LA >= p) & (LA <= q) & (LO >= a_) & (LO <= b_)
part_bodele = 100 * fixe[boite].mean(); repli = part_bodele > 10
if repli:
    if JEU == "A": sd5, sc5 = NB["F5 (clean, Dec 2022)"]; fixe = sd5 / np.maximum(sc5, 1) > PERSIST
    else: fixe = np.zeros_like(fixe)
exclu = fixe | relief

# ERA5 U10 toutes les 3 h (toutes les fenêtres)
tmp = {}
with open(B / "era5/era5_sfc_fenetres.grib", "rb") as f:
    while True:
        g = eccodes.codes_grib_new_from_file(f)
        if g is None: break
        nm = eccodes.codes_get(g, "shortName")
        if nm in ("10u", "10v"):
            t = pd.Timestamp(str(eccodes.codes_get(g, "dataDate")) + f"{eccodes.codes_get(g, 'dataTime'):04d}")
            tmp[(nm, t)] = eccodes.codes_get_values(g).reshape(eccodes.codes_get(g, "Nj"), eccodes.codes_get(g, "Ni"))
        eccodes.codes_release(g)
U = {t: np.hypot(tmp[("10u", t)], tmp[("10v", t)]) for (nm, t) in tmp if nm == "10u" and ("10v", t) in tmp}; del tmp
elat, elon = np.linspace(28, 0, 113), np.linspace(0, 32, 129)
tE = pd.DatetimeIndex(sorted(U))

# 2e passage : détection fenêtre par fenêtre
st = np.ones((3, 3), bool); disque = np.hypot(*np.mgrid[-RAYON:RAYON + 1, -RAYON:RAYON + 1]) <= RAYON
ev, info = [], {}
for nom, (d0, d1) in FEN.items():
    T, Dm, Cl, illis = [], [], [], 0
    for f in fichiers(d0, d1):
        n = Path(f).name
        try: d, c = lire(f)
        except OSError: illis += 1; continue
        T.append(pd.Timestamp(n[5:15] + " " + n[16:18] + ":00")); Dm.append(d); Cl.append(c)
    info[nom] = (len(T), illis)
    if not T: continue
    Dm, Cl = np.array(Dm), np.array(Cl); T = pd.DatetimeIndex(T)
    for k in range(1, len(T)):
        if T[k] - T[k - 1] != pd.Timedelta(hours=1): continue
        neuf = Dm[k] & ~ndimage.binary_dilation(Dm[k - 1], structure=disque) & Cl[k - 1] & ~exclu
        lab, nb = ndimage.label(neuf, structure=st)
        for i in range(1, nb + 1):
            m = lab == i
            if m.sum() < NMIN: continue
            y, x = LA[m].mean(), LO[m].mean()
            reg = next((z for z, (p, q, a, b) in REG.items() if p <= y <= q and a <= x <= b), "autre")
            j = tE.get_indexer([T[k]], method="nearest")[0]; te = tE[j]
            u = U[te][np.abs(elat - y).argmin(), np.abs(elon - x).argmin()] if abs(te - T[k]) <= pd.Timedelta(hours=1.5) else np.nan
            nuit = not 6 <= T[k].hour <= 16; conf = np.nan
            if nuit:
                t7 = T[k].normalize() + pd.Timedelta(days=1 if T[k].hour >= 17 else 0, hours=7)
                if t7 in T:
                    k7 = T.get_loc(t7); rad = min(400.0, 50.0 * (t7 - T[k]) / pd.Timedelta(hours=1)) / 3.7
                    iy, ix = np.abs(lat - y).argmin(), np.abs(lon - x).argmin()
                    yy, xx = np.ogrid[-iy:H - iy, -ix:W - ix]
                    zone = (yy ** 2 + xx ** 2 <= rad ** 2) & ~exclu & Cl[k7]
                    conf = 100.0 * Dm[k7][zone].mean() if zone.sum() > 0 else np.nan
            garde = (not nuit) or (conf == conf and conf > 5.0)
            ev.append({"fenetre": nom, "t": T[k], "heure_utc": T[k].hour, "lat": y, "lon": x, "pixels": int(m.sum()), "region": reg,
                       "U10_era5": u, "nuit": nuit, "pct_poussiere_07utc": conf, "garde": garde})
    del Dm, Cl
A = pd.DataFrame(ev); A.to_csv(B / f"synthese/debuts_soulevement_saisons{SUF}.csv", index=False, float_format="%.3f")

L = [f"Débuts de soulèvement sur 5 fenêtres (SEVIRI horaire + ERA5 3 h) — {pd.Timestamp.now():%d/%m/%Y}",
     f"Masque des faux signaux fixes (5 fenêtres réunies) : {100 * fixe.mean():.1f} % des pixels ; part de la boîte Bodélé exclue : {part_bodele:.1f} %"
     + (" → > 10 % : masque recalculé sur F5 seule (règle prévue)" if repli else " (≤ 10 % : masque gardé)"),
     f"Relief > 800 m exclu : {100 * relief.mean():.1f} % des pixels", ""]
L.append(f"{'fenêtre':26s} {'images':>6s} {'illis.':>6s} {'cand.':>6s} {'nuit':>5s} {'n.conf':>6s} {'gardés':>6s} {'Bodélé':>6s} {'Djourab':>7s} "
         f"{'06–11h':>7s} {'U10 méd':>7s} {'>6,5':>5s} {'>8':>4s}")
for nom in FEN:
    s = A[A.fenetre == nom] if len(A) else A; g = s[s.garde] if len(s) else s; ok = g.U10_era5.notna() if len(g) else []
    if len(g) == 0:
        L.append(f"{nom:26s} {info[nom][0]:6d} {info[nom][1]:6d} {len(s):6d}   (aucun début gardé)"); continue
    L.append(f"{nom:26s} {info[nom][0]:6d} {info[nom][1]:6d} {len(s):6d} {int(s.nuit.sum()):5d} {int((s.nuit & s.garde).sum()):6d} {len(g):6d} "
             f"{int((g.region == 'Bodélé').sum()):6d} {int((g.region == 'Djourab').sum()):7d} {100 * g.heure_utc.between(6, 11).mean():6.0f}% "
             f"{g.U10_era5.median():7.1f} {100 * (g.U10_era5[ok] > 6.5).mean():4.0f}% {100 * (g.U10_era5[ok] > 8).mean():3.0f}%")
G = A[A.garde]; P = A[~A.fenetre.str.startswith("F5")] if JEU == "A" else A; GP = P[P.garde]
L += ["", f"Fenêtres poussière réunies : {len(P)} candidats, dont {int(P.nuit.sum())} de nuit ; {int((P.nuit & P.garde).sum())} débuts de nuit confirmés ; "
      f"{len(GP)} débuts gardés",
      "  par région : " + ", ".join(f"{z} {n}" for z, n in GP.region.value_counts().items()),
      "  heure (UTC) : " + ", ".join(f"{h:02d} h : {n}" for h, n in GP.heure_utc.value_counts().sort_index().items()),
      f"  U10 ERA5 : médiane {GP.U10_era5.median():.1f} m/s ; > 6,5 m/s : {100 * (GP.U10_era5.dropna() > 6.5).mean():.0f} %"]
nc = P[P.nuit & P.garde]
if len(nc):
    L.append("  débuts de nuit confirmés (à vérifier un par un) :")
    for _, r in nc.iterrows():
        L.append(f"    {r.fenetre[:3]} {r.t:%d/%m/%Y %H} UTC  {r.lat:5.1f} N {r.lon:5.1f} E  {r.region:15s} {r.pixels:4d} px  U10 {r.U10_era5:4.1f} m/s  "
                 f"poussière à 07 UTC {r.pct_poussiere_07utc:4.1f} %")
txt = "\n".join(L); print(txt); (B / f"synthese/debuts_soulevement_saisons{SUF}.txt").write_text(txt + "\n")

# figure : carte des débuts gardés (fenêtres poussière), heure des débuts, vent ERA5 ; F5 en contour pour comparaison
fig = plt.figure(figsize=(19, 5.6)); gs = fig.add_gridspec(1, 3, width_ratios=[1.7, 1, 1], wspace=0.3)
a = fig.add_subplot(gs[0])
if len(GP):
    h2, ye, xe = np.histogram2d(GP.lat, GP.lon, bins=[np.arange(10, 24.01, 0.5), np.arange(3, 26.01, 0.5)])
    bornes = [1, 2, 4, 8, 16]; cm = ListedColormap(plt.get_cmap("Oranges")(np.linspace(0.3, 0.95, len(bornes) - 1))); cm.set_over("#4a1d05")
    pm = a.pcolormesh(xe, ye, np.ma.masked_less(h2, 1), cmap=cm, norm=BoundaryNorm(bornes, cm.N), shading="auto")
    fig.colorbar(pm, ax=a, extend="max", label="number of dust onsets per 0.5° cell (4 dust windows)")
G5 = G[G.fenetre.str.startswith("F5")] if JEU == "A" else G.iloc[:0]
a.plot(G5.lon, G5.lat, "o", mfc="none", mec="#2c5d8f", ms=6, label="onsets in F5 (clean window, Dec 2022)")
a.contour(LO, LA, relief.astype(float), levels=[0.5], colors="0.5", linewidths=0.6)
for z, (p_, q, x0, x1) in REG.items():
    a.add_patch(plt.Rectangle((x0, p_), x1 - x0, q - p_, fill=False, ec="k", lw=0.8, ls="--"))
    a.text(x1 + 0.1, q - 0.1, {"bande du trajet": "band on the way", "Djourab": "north of Faya"}.get(z, z), fontsize=7.5, va="top")
a.plot(15.05, 12.13, "k*", ms=9); a.legend(fontsize=7.5, loc="lower right", frameon=False)
a.set(xlim=(3, 26), ylim=(10, 23.5), aspect="equal", title="Where: dust onsets, 4 dust windows 2022–2025\n(grey line: terrain > 800 m, excluded)")
b2 = fig.add_subplot(gs[1])
if len(GP):
    hb = GP.groupby(["heure_utc", GP.region.eq("Bodélé")]).size().unstack(fill_value=0).reindex(range(24), fill_value=0)
    b2.bar(hb.index, hb.get(True, 0), color="#d4531a", label="Bodélé")
    b2.bar(hb.index, hb.get(False, 0), bottom=hb.get(True, 0), color="#9a9a9a", label="elsewhere")
b2.axvspan(6, 11, color="#fff3c4", zorder=0)
b2.set(xlabel="hour (UTC)", ylabel="number of onsets", xticks=range(0, 24, 3), title="When: hour of dust onsets (4 dust windows)\n(yellow: 06–11 UTC, expected)")
b2.legend(fontsize=8, frameon=False); b2.spines[["top", "right"]].set_visible(False)
c = fig.add_subplot(gs[2])
if len(GP): c.hist(GP.U10_era5.dropna(), bins=np.arange(0, 16.1, 1), color="#2c5d8f")
for s_ in (6.5, 8): c.axvline(s_, color="#d4531a", ls="--", lw=1)
c.set(xlabel="ERA5 10 m wind at the onset (m/s)", ylabel="number of onsets", title="Wind: ERA5 at the place and time of onset\n(dashed: thresholds 6.5 and 8 m/s)")
c.spines[["top", "right"]].set_visible(False)
out = B / f"synthese/fig_debuts_soulevement_saisons{SUF}.png"; fig.savefig(out, dpi=105, bbox_inches="tight"); print(out)
