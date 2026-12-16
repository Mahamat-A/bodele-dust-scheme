"""Notre carte des sources (SEVIRI) contre des cartes faites SANS SEVIRI — 12/12/2026. Règles écrites AVANT dans PLAN_SUITE.md :
  carte MODIS : fréquence des pixels-passages Deep Blue avec AOD ≥ 0,5 parmi les valides, décembre–mars 2020-21 → 2024-25, Terra + Aqua,
  cases de 1° (10–23 N, 3–26 E), case retenue si ≥ 50 passages valides par pixel en moyenne ; sensibilité AOD ≥ 0,2 (sans règle).
  R1 Spearman(notre fréquence, MODIS ≥ 0,5) > 0,4 ; R2 cases de Bodélé dans les 10 % les plus hautes de MODIS ; R3 cases du Djourab sous
  la médiane MODIS. CONFIRMÉE si R1, R2, R3 ; PARTIELLEMENT si R1 seule ; NON CONFIRMÉE sinon.
  Parajuli & Zender 2017 (SSM) : description seulement.
Sorties : synthese/carte_modis_independante.txt, .npz, fig_carte_modis_independante.png
"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import spearmanr
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
B = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(B / "scripts")); import modis_gibs as mg

LAT0, LAT1, LON0, LON1 = 10, 23, 3, 26; NY, NX = LAT1 - LAT0, LON1 - LON0
BODELE = (16.3, 17.7, 16.5, 19.0); DJOURAB = (17.8, 20.0, 17.0, 21.0)
notre = np.load(B / "synthese/carte_sources_1deg_A5fen.npy")             # NaN = case non retenue (< 50 occasions)

# --- carte MODIS : comptes par pixel 0,05° ; décodage vectorisé, identique à modis_gibs.lire (vérifié sur une image ci-dessous)
from PIL import Image
t = mg.table(); n_val = n05 = n02 = None; nimg = 0
CLES = np.array(sorted((r << 16) | (g << 8) | b_ for (r, g, b_) in t), dtype=np.int64)
VALS = np.array([t[((k >> 16) & 255, (k >> 8) & 255, k & 255)] for k in CLES], dtype=float)
def lire_vite(f):
    im = np.asarray(Image.open(f).convert("RGBA")).astype(np.int64)
    k = (im[..., 0] << 16) | (im[..., 1] << 8) | im[..., 2]
    i = np.clip(np.searchsorted(CLES, k), 0, len(CLES) - 1)
    a = np.where((im[..., 3] > 0) & (CLES[i] == k), VALS[i], np.nan)
    lat = 25 - (np.arange(im.shape[0]) + 0.5) * 22 / im.shape[0]; lon = 3 + (np.arange(im.shape[1]) + 0.5) * 26 / im.shape[1]
    return a, lat, lon
_f = sorted(mg.DOS.glob("Terra_DB_2021-03-2*.png"))[0]
_a1 = mg.lire(_f, t)[0]; _a2 = lire_vite(_f)[0]
assert np.array_equal(np.isnan(_a1), np.isnan(_a2)) and np.allclose(_a1[np.isfinite(_a1)], _a2[np.isfinite(_a2)]), "décodage rapide différent"
print("décodage rapide identique à modis_gibs.lire sur", _f.name)
jours = [d for a in range(2020, 2025) for d in pd.date_range(f"{a}-12-01", f"{a + 1}-03-31")]
for d in jours:
    for sat in ("Terra", "Aqua"):
        f = mg.DOS / f"{sat}_DB_{d:%Y-%m-%d}.png"
        if not f.exists():
            continue
        a, la, lo = lire_vite(f)
        if n_val is None:
            n_val, n05, n02 = (np.zeros(a.shape) for _ in range(3)); LA, LO = np.meshgrid(la, lo, indexing="ij")
        v = np.isfinite(a); n_val += v; n05 += v & (a >= 0.5); n02 += v & (a >= 0.2); nimg += 1
iy, ix = np.floor(LA - LAT0).astype(int), np.floor(LO - LON0).astype(int)
dedans = (iy >= 0) & (iy < NY) & (ix >= 0) & (ix < NX)
def par_case(x):
    s = np.zeros((NY, NX)); np.add.at(s, (iy[dedans], ix[dedans]), x[dedans]); return s
npx = par_case(np.ones_like(n_val)); V = par_case(n_val)
f05 = np.where(V / npx >= 50, 100 * par_case(n05) / np.maximum(V, 1), np.nan)
f02 = np.where(V / npx >= 50, 100 * par_case(n02) / np.maximum(V, 1), np.nan)

# --- Parajuli SSM, moyenne par case
z = np.load(B / "donnees/parajuli_ssm/ssm_domaine_2-26N_2-30E.npz")
PLA, PLO = np.meshgrid(z["lat"], z["lon"], indexing="ij"); ssm = z["ssm"].astype(float)
jy, jx = np.floor(PLA - LAT0).astype(int), np.floor(PLO - LON0).astype(int); okp = (jy >= 0) & (jy < NY) & (jx >= 0) & (jx < NX) & np.isfinite(ssm)
s_ssm = np.zeros((NY, NX)); n_ssm = np.zeros((NY, NX)); np.add.at(s_ssm, (jy[okp], jx[okp]), ssm[okp]); np.add.at(n_ssm, (jy[okp], jx[okp]), 1)
SSM = np.where(n_ssm > 100, s_ssm / np.maximum(n_ssm, 1), np.nan)

clat = LAT0 + np.arange(NY) + 0.5; clon = LON0 + np.arange(NX) + 0.5; CLA, CLO = np.meshgrid(clat, clon, indexing="ij")
dans = lambda b: (CLA >= b[0]) & (CLA <= b[1]) & (CLO >= b[2]) & (CLO <= b[3])
com = np.isfinite(notre) & np.isfinite(f05)
r1 = spearmanr(notre[com], f05[com]).statistic; r1_02 = spearmanr(notre[com], f02[com]).statistic
c2 = np.isfinite(notre) & np.isfinite(SSM); r_ssm = spearmanr(notre[c2], SSM[c2]).statistic
p90, med = np.nanpercentile(f05[com], 90), np.nanmedian(f05[com])
bod = dans(BODELE) & com; djo = dans(DJOURAB) & com
R1 = r1 > 0.4; R2 = bool(bod.any() and (f05[bod] >= p90).all()); R3 = bool(djo.any() and (f05[djo] < med).all())
verdict = "CONFIRMÉE" if (R1 and R2 and R3) else ("PARTIELLEMENT CONFIRMÉE" if R1 else "NON CONFIRMÉE")
k = np.nanargmax(np.where(com, f05, np.nan)); ky, kx = divmod(k, NX)
rang = lambda m: ", ".join(f"{clat[a]:.1f}N {clon[b]:.1f}E : {f05[a, b]:.1f} % (rang {int((f05[com] > f05[a, b]).sum()) + 1}/{com.sum()})" for a, b in zip(*np.where(m)))
L = [f"Carte des sources SEVIRI contre cartes sans SEVIRI — {pd.Timestamp.now():%d/%m/%Y %H:%M}",
     f"MODIS Deep Blue : {nimg} images (Terra + Aqua, déc–mars 2020-21 → 2024-25, {len(jours)} jours) ; cases communes {com.sum()}",
     f"R1 Spearman(notre carte, MODIS AOD ≥ 0,5) = {r1:+.2f} (règle > 0,4) → {'OUI' if R1 else 'NON'} ; sensibilité AOD ≥ 0,2 : {r1_02:+.2f}",
     f"R2 Bodélé dans les 10 % les plus hauts de MODIS (seuil {p90:.1f} %) → {'OUI' if R2 else 'NON'} : {rang(bod)}",
     f"R3 Djourab sous la médiane MODIS ({med:.1f} %) → {'OUI' if R3 else 'NON'} : {rang(djo)}",
     f"maximum MODIS : {clat[ky]:.1f}N {clon[kx]:.1f}E ({f05[ky, kx]:.1f} %)",
     f"VERDICT (règle écrite avant) : carte {verdict} par un satellite indépendant",
     f"(description) Parajuli SSM : Spearman avec notre carte {r_ssm:+.2f} ({c2.sum()} cases) ; SSM Bodélé {np.nanmean(SSM[dans(BODELE)]):.2f}, "
     f"Djourab {np.nanmean(SSM[dans(DJOURAB)]):.2f}, médiane des cases {np.nanmedian(SSM[c2]):.2f}"]
print("\n".join(L)); (B / "synthese/carte_modis_independante.txt").write_text("\n".join(L) + "\n")
np.savez(B / "synthese/carte_modis_independante.npz", f05=f05, f02=f02, ssm=SSM, notre=notre)

fig, ax = plt.subplots(1, 4, figsize=(19, 4.6))
ext = [LON0, LON1, LAT0, LAT1]
for a, (titre, x, cm) in zip(ax[:3], (("Our map: SEVIRI onset frequency (%)", notre, "Oranges"),
                                     ("MODIS Deep Blue: % of passes with AOD ≥ 0.5\n(Dec–Mar 2020-21 to 2024-25)", f05, "Oranges"),
                                     ("Parajuli & Zender (2017) sediment supply map", SSM, "Oranges"))):
    im = a.imshow(x, origin="lower", extent=ext, cmap=cm, aspect="auto"); plt.colorbar(im, ax=a, shrink=0.8)
    for b, c in ((BODELE, "#1f4e79"), (DJOURAB, "#555555")):
        a.add_patch(plt.Rectangle((b[2], b[0]), b[3] - b[2], b[1] - b[0], fill=False, ec=c, lw=1.6))
    a.plot(15.06, 12.13, "k*", ms=9); a.set_title(titre, fontsize=10); a.set_xlabel("longitude (°E)")
ax[0].set_ylabel("latitude (°N)")
ax[3].scatter(f05[com], notre[com], s=18, c="#d4531a", alpha=0.75, label="1° cells")
ax[3].scatter(f05[bod], notre[bod], s=40, facecolors="none", edgecolors="#1f4e79", lw=1.6, label="Bodélé")
ax[3].scatter(f05[djo], notre[djo], s=40, facecolors="none", edgecolors="#555555", lw=1.6, label="Djourab")
ax[3].set_xlabel("MODIS: % of passes with AOD ≥ 0.5"); ax[3].set_ylabel("our SEVIRI onset frequency (%)")
ax[3].set_title(f"Spearman {r1:+.2f} (rule > 0.4)", fontsize=10); ax[3].legend(fontsize=8); ax[3].grid(alpha=0.3)
fig.tight_layout(); fig.savefig(B / "synthese/fig_carte_modis_independante.png", dpi=130); print(B / "synthese/fig_carte_modis_independante.png")
