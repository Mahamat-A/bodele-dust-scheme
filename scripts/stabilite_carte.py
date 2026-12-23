"""Test de stabilité de la carte des sources (10/12/2026) : deux cartes construites avec des jours COMPLÈTEMENT différents se ressemblent-elles ?
Carte A = 5 fenêtres F4, F5, F6, F8, F10 (synthese/carte_sources_1deg_A5fen.npy, déjà utilisée) ;
Carte B = 5 autres fenêtres F1, F2, F3, F7, F9 (synthese/carte_sources_1deg_B.npy : débuts de jour, mêmes règles, JEU=B).
Règles et prédictions écrites AVANT d'avoir la carte B :
  S1 corrélation de rang de Spearman entre A et B sur les cases de 1° retenues dans les deux (≥ 50 heures claires) > 0,4 ;
  S2 la case maximale de B est dans le complexe de Bodélé (15,5–18 N ; 14,5–19,5 E), comme celle de A ;
  S3 au moins 3 des 5 cases les plus fortes de B touchent (même case ou case voisine, diagonales comprises) une des 5 plus fortes de A ;
  S4 dans les deux cartes, la fréquence moyenne du Djourab (17,8–20 N ; 17–21 E) est < 10 % de celle du complexe de Bodélé ;
  S5 seuil « toutes cases sources » de B à moins de 1,5 m/s de celui de A (9,2 m/s).
  Si S1 à S4 tiennent, la carte est jugée stable et on construit la carte finale sur les 10 fenêtres (JEU=AB).
  stabilite_carte.py  ->  synthese/stabilite_carte.txt, synthese/fig_stabilite_carte.png
"""
import re
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap

B = Path(__file__).resolve().parents[1]
A_ = np.load(B / "synthese/carte_sources_1deg_A5fen.npy"); B_ = np.load(B / "synthese/carte_sources_1deg_B.npy")
clat = 10 + np.arange(13) + 0.5; clon = 3 + np.arange(23) + 0.5; CLA, CLO = np.meshgrid(clat, clon, indexing="ij")
boite = lambda b: (CLA >= b[0]) & (CLA <= b[1]) & (CLO >= b[2]) & (CLO <= b[3])
CX, DJ = boite((15.5, 18.0, 14.5, 19.5)), boite((17.8, 20.0, 17.0, 21.0))
ok = np.isfinite(A_) & np.isfinite(B_)
rho = spearmanr(A_[ok], B_[ok]).statistic


def top5(z):
    zz = np.where(np.isfinite(z), z, -1); idx = np.argsort(zz.ravel())[::-1][:5]; return [divmod(i, 23) for i in idx]


tA, tB = top5(A_), top5(B_)
touche = sum(any(abs(a - c) <= 1 and abs(b - d) <= 1 for c, d in tA) for a, b in tB)
kB = divmod(np.nanargmax(B_), 23); kA = divmod(np.nanargmax(A_), 23)
djr = {n: np.nanmean(z[DJ]) / np.nanmean(z[CX]) for n, z in (("A", A_), ("B", B_))}


def seuil(f):
    t = (B / f).read_text(); m = re.search(r"toutes les cases sources\s+.*?SEUIL ([\d.]+) m/s \[([\d.]+)–([\d.]+)\]", t)
    return tuple(float(x) for x in m.groups()) if m else (np.nan,) * 3


sA, sB = seuil("synthese/carte_sources_seuils.txt"), seuil("synthese/carte_sources_seuils_B.txt")
L = [f"Stabilité de la carte des sources — A (F4, F5, F6, F8, F10) contre B (F1, F2, F3, F7, F9), jours différents",
     f"S1 Spearman A/B sur {ok.sum()} cases : {rho:+.2f} (prédit > 0,4) → {'OUI' if rho > 0.4 else 'NON'}",
     f"S2 case max de B : {clat[kB[0]]:.1f} N {clon[kB[1]]:.1f} E (A : {clat[kA[0]]:.1f} N {clon[kA[1]]:.1f} E) → {'OUI' if CX[kB] else 'NON'}",
     f"S3 cases top 5 de B qui touchent le top 5 de A : {touche} / 5 (prédit ≥ 3) → {'OUI' if touche >= 3 else 'NON'}",
     f"S4 Djourab / complexe : A {100 * djr['A']:.0f} %, B {100 * djr['B']:.0f} % (prédit < 10 % dans les deux) → {'OUI' if max(djr.values()) < 0.10 else 'NON'}",
     f"S5 seuil toutes cases sources : A {sA[0]:.1f} [{sA[1]:.1f}–{sA[2]:.1f}], B {sB[0]:.1f} [{sB[1]:.1f}–{sB[2]:.1f}] m/s ; écart {abs(sA[0] - sB[0]):.1f} (prédit ≤ 1,5) → "
     f"{'OUI' if abs(sA[0] - sB[0]) <= 1.5 else 'NON'}",
     "Top 5 A : " + ", ".join(f"{clat[a]:.1f}N {clon[b]:.1f}E" for a, b in tA),
     "Top 5 B : " + ", ".join(f"{clat[a]:.1f}N {clon[b]:.1f}E" for a, b in tB)]
txt = "\n".join(L); print(txt); (B / "synthese/stabilite_carte.txt").write_text(txt + "\n")

fig, ax = plt.subplots(1, 3, figsize=(19, 5.2), gridspec_kw={"width_ratios": [1.3, 1.3, 1]})
for a, z, ti in ((ax[0], A_, "Map A: windows F4, F5, F6, F8, F10"), (ax[1], B_, "Map B: windows F1, F2, F3, F7, F9 (different days)")):
    zmax = np.nanmax(z); pas = zmax / 4; cm = ListedColormap(plt.get_cmap("Oranges")(np.linspace(0.3, 0.95, 3)))
    p = a.pcolormesh(np.arange(3, 27), np.arange(10, 24), np.ma.masked_less(z, pas), cmap=cm, norm=BoundaryNorm([pas, 2 * pas, 3 * pas, zmax], cm.N))
    fig.colorbar(p, ax=a, shrink=0.8, label="daytime onsets per 100 clear hours", format="%.2g")
    for b_, n in (((15.5, 18.0, 14.5, 19.5), "Bodélé complex"), ((17.8, 20.0, 17.0, 21.0), "north of Faya")):
        a.add_patch(plt.Rectangle((b_[2], b_[0]), b_[3] - b_[2], b_[1] - b_[0], fill=False, ec="k", lw=0.8, ls="--")); a.text(b_[2], b_[1] + 0.2, n, fontsize=8)
    a.plot(15.05, 12.13, "k*", ms=9); a.set(xlim=(3, 26), ylim=(10, 23), aspect="equal", title=ti)
c = ax[2]; c.plot(A_[ok], B_[ok], "o", color="#2c5d8f", ms=4, alpha=0.7)
c.plot(A_[ok & CX], B_[ok & CX], "o", color="#d4531a", ms=6, label="Bodélé complex cells")
c.set(xlabel="map A (onsets per 100 clear hours)", ylabel="map B", title=f"Cell by cell (Spearman {rho:+.2f})")
c.legend(fontsize=8, frameon=False); c.spines[["top", "right"]].set_visible(False)
out = B / "synthese/fig_stabilite_carte.png"; fig.tight_layout(); fig.savefig(out, dpi=100, bbox_inches="tight"); print(out)
