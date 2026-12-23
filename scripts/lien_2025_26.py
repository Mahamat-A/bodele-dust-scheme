"""Test du schéma FIGÉ sur une saison jamais vue : 2025-26 (11/12/2026). Règles écrites avant : PLAN_SUITE.md (« Test sur une saison jamais vue »).
Le cœur du calcul (E1, N, I2) est COPIÉ SANS CHANGEMENT de lien_ndjamena_v2.py (= lien_ndjamena_v3.py) ; seuls les fichiers ERA5 lus changent (era5/saison_2025-26).
Observation : METAR GHCNh de N'Djamena (pas de PM2.5 après mars 2025).  -> synthese/lien_2025_26.txt, .csv, fig_lien_2025_26.png"""
import sys
import glob
from pathlib import Path
import numpy as np, pandas as pd, eccodes, netCDF4
from scipy.stats import spearmanr, rankdata
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

B = Path(__file__).resolve().parents[1]
BOX = (15.5, 18.0, 14.5, 19.5); UT = 9.2; C = 2.74e-11; ND = (12.1348, 15.0557); RAYON = 300.0; R_T = 6.371e6
DT = 900.0; NPAS = int(72 * 3600 / DT)
sys.path.insert(0, str(B / "scripts")); from ghcnh_jour import jours

# --- ERA5 : surface (CDS) et vents 925 / 850 (CDS pl2_0.grib sinon NCAR)
sfc, W = {}, {}
for f in sorted(glob.glob(str(B / "era5/saison_2025-26/sfc_*.grib"))):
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
pl_cds = sorted(glob.glob(str(B / "era5/saison_2025-26/pl_*.grib")))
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
    for f in sorted(glob.glob(str(B / "era5/saison_2025-26/AUCUN/*.nc"))):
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

# ======================= à partir d'ici : nouveau (contrôles, observation METAR, règles T1–T3) =======================
def partielle(x, y, z):
    rx, ry, rz = rankdata(x), rankdata(y), rankdata(z)
    ex = rx - np.polyval(np.polyfit(rz, rx, 1), rz); ey = ry - np.polyval(np.polyfit(rz, ry, 1), rz); return np.corrcoef(ex, ey)[0, 1]
rs = lambda a, b: spearmanr(a, b).statistic
L = [f"Test du schéma figé sur la saison 2025-26 — {pd.Timestamp.now():%d/%m/%Y} — vents {src_pl}"]
# --- Q2 : entrées ERA5
Ts = pd.DatetimeIndex(T_sfc)
U_b = np.array([np.hypot(sfc[("10u", t)], sfc[("10v", t)])[mB].max() for t in T_sfc]); sw_b = np.array([sfc[("swvl1", t)][mB].mean() for t in T_sfc])
fr_b = np.array([(np.hypot(sfc[("10u", t)], sfc[("10v", t)])[mB] > UT).mean() for t in T_sfc])
L += ["", f"Q2 ERA5 : {len(T_sfc)} échéances de surface (attendu 1208), doublons {Ts.duplicated().sum()}, de {Ts.min()} à {Ts.max()} ; "
      f"vent 925 : {len(TW[925])}, 850 : {len(TW[850])}",
      f"   boîte de Bodélé : Umax moyen {U_b.mean():.2f} m/s (5 saisons : 8,16–8,91) ; part > Ut {fr_b.mean():.3f} (0,082–0,133) ; swvl1 {sw_b.mean():.4f} (≈ 0,006–0,008)",
      f"   cases sources lâchées {len(cases)} ; trajectoires {n_traj}, arrivées {n_arr} ({100 * n_arr / max(n_traj, 1):.0f} %)"]
# --- observation METAR (GHCNh)
g = jours("CDI0000FTTJ"); g = g[g.n >= 6]; g["mvis"] = -g.vis_min
Ej = pd.Series(Ej); I2s = pd.Series(I2)
D = pd.DataFrame(index=pd.date_range("2025-11-02", "2026-03-31"))
D["E1"] = Ej.reindex(D.index - pd.Timedelta(days=1)).values; D["N"] = N_.reindex(D.index); D["I2"] = I2s.reindex(D.index).fillna(0.0)
D = D.join(g[["mvis", "vis_min", "pous", "n"]], how="inner").dropna(subset=["E1", "N", "mvis"])
D.to_csv(B / "synthese/lien_2025_26.csv", float_format="%.4g")
T = D[D.index.month != 11]; Nv = D[D.index.month == 11]
t1, t2, t3 = rs(T.E1, T.mvis), partielle(T.E1, T.mvis, T.N), rs(T.I2, T.mvis)
L += ["", f"TEST 2025-26, décembre–mars : {len(T)} jours valides",
      f"  T1 Spearman(E1, −vis_min) {t1:+.2f} (règle > 0,25) → {'TENUE' if t1 > 0.25 else 'NON TENUE'}",
      f"  T2 partielle E1 | N {t2:+.2f} (règle > 0,20) → {'TENUE' if t2 > 0.20 else 'NON TENUE'} ; N seul {rs(T.N, T.mvis):+.2f}",
      f"  T3 Spearman(I2, −vis_min) {t3:+.2f} (règle > 0,20) → {'TENUE' if t3 > 0.20 else 'NON TENUE'} ; jours avec I2 > 0 : {int((T.I2 > 0).sum())}",
      "  CONCLUSION (règle écrite avant) : " + ("LE SCHÉMA TIENT SUR UNE SAISON NOUVELLE" if (t1 > 0.25 and t2 > 0.20) else "LE SCHÉMA NE TIENT PAS SUR 2025-26 (T1 et T2 non tenues ensemble)")]
# intervalle par rééchantillonnage (description)
rng = np.random.default_rng(0); bs = []
for _ in range(2000):
    k = rng.integers(0, len(T), len(T)); bs.append(rs(T.E1.values[k], T.mvis.values[k]))
L.append(f"  (description) intervalle 95 % de T1 par rééchantillonnage des jours : {np.percentile(bs, 2.5):+.2f} à {np.percentile(bs, 97.5):+.2f}")
q = pd.qcut(T.E1.rank(method="first"), 3, labels=["bas", "moyen", "haut"])
L.append("  (description) part des jours de poussière par tiers de E1 : " + ", ".join(f"{k} {T.pous[q == k].mean():.2f}" for k in ["bas", "moyen", "haut"]))
L.append(f"  (description) novembre 2025, sans règle : {len(Nv)} jours, Spearman(E1, −vis_min) {rs(Nv.E1, Nv.mvis):+.2f}")
# --- références : 5 saisons, même observation GHCNh, décembre–mars
V = pd.read_csv(B / "synthese/lien_ndjamena_v3.csv", parse_dates=["t"]).set_index("t")[["E1", "N", "I2", "saison", "test"]]
R = V.join(g[["mvis", "pous"]], how="inner"); R = R[R.index.month != 11]
L += ["", "RÉFÉRENCES (5 saisons connues, même observation GHCNh, décembre–mars, tous les jours) : T1 / T2 / T3"]
ref = {}
for s in range(2020, 2025):
    x = R[R.saison == s]; ref[s] = (rs(x.E1, x.mvis), partielle(x.E1, x.mvis, x.N), rs(x.I2, x.mvis))
    L.append(f"  {s}-{str(s + 1)[2:]} ({len(x)} j) : {ref[s][0]:+.2f} / {ref[s][1]:+.2f} / {ref[s][2]:+.2f}")
x = R; L.append(f"  5 saisons réunies ({len(x)} j) : {rs(x.E1, x.mvis):+.2f} / {partielle(x.E1, x.mvis, x.N):+.2f} / {rs(x.I2, x.mvis):+.2f}")
# --- Faya (description)
fy = jours("CDI0000FTTY"); fy = fy[fy.n >= 4]
E0 = Ej.copy(); E0.index = pd.DatetimeIndex(E0.index)
Fz = pd.DataFrame({"E": E0}).join(fy[["pous"]], how="inner"); Fz = Fz[Fz.index.month != 11]
if len(Fz) > 10:
    fort = Fz.E >= Fz.E[Fz.E > 0].quantile(0.5) if (Fz.E > 0).any() else Fz.E > 0
    L.append(f"\nFaya 2025-26 (description, déc–mars, {len(Fz)} jours) : poussière les jours E ≥ médiane des E > 0 : {Fz.pous[fort].mean():.2f} ; jours E = 0 : {Fz.pous[Fz.E == 0].mean():.2f}")
txt = "\n".join(L); print(txt); (B / "synthese/lien_2025_26.txt").write_text(txt + "\n")
# --- figure
fig, ax = plt.subplots(1, 3, figsize=(19, 4.8), gridspec_kw={"width_ratios": [2.3, 1, 1]})
a = ax[0]; a.bar(T.index, T.mvis + 10, color=np.where(T.pous, "#d4531a", "#bbbbbb"), width=0.9, label="10 − visibilité min. (km) ; orange = jour de poussière METAR")
a.set_ylabel("10 − visibilité minimale (km)"); a2 = a.twinx(); a2.plot(T.index, T.E1 / 1e9, color="#2c5d8f", lw=1.4, label="émission de Bodélé la veille (E1, Tg)")
a2.set_ylabel("Tg"); a.set_title("Saison 2025-26 (jamais vue) : émission calculée de Bodélé et visibilité à N'Djamena")
h1, l1 = a.get_legend_handles_labels(); h2, l2 = a2.get_legend_handles_labels(); a.legend(h1 + h2, l1 + l2, fontsize=8, frameon=False, loc="upper left")
a = ax[1]; xs = np.arange(6); labs = [f"{s}-{str(s + 1)[2:]}" for s in range(2020, 2025)] + ["2025-26"]
for k, (nm, thr, col) in enumerate((("T1 E1", 0.25, "#2c5d8f"), ("T2 E1|N", 0.20, "#6f93bd"), ("T3 I2", 0.20, "#d4531a"))):
    vals = [ref[s][k] for s in range(2020, 2025)] + [(t1, t2, t3)[k]]
    a.plot(xs, vals, "o-", color=col, label=f"{nm} (seuil {thr})"); a.plot(5, vals[-1], "o", ms=11, mfc="none", mec="k")
a.axhline(0.25, color="#2c5d8f", ls="--", lw=0.8); a.axhline(0.20, color="#d4531a", ls=":", lw=0.8); a.axvspan(4.5, 5.5, color="0.92")
a.set_xticks(xs, labs, rotation=30, fontsize=8); a.set(ylabel="Spearman (décembre–mars)", title="Règles T1–T3 : 2025-26 et saisons connues"); a.legend(fontsize=7, frameon=False)
a = ax[2]; fr = [T.pous[q == k].mean() for k in ["bas", "moyen", "haut"]]
a.bar(range(3), fr, color=["#c9d9ea", "#6f93bd", "#2c5d8f"]); a.set_xticks(range(3), ["E1 bas", "E1 moyen", "E1 haut"])
a.set(ylabel="part des jours de poussière METAR", title="2025-26 : poussière à N'Djamena\nselon l'émission de Bodélé la veille"); a.set_ylim(0, 1)
for a in ax: a.spines[["top"]].set_visible(False); a.grid(alpha=.2)
fig.tight_layout(); fig.savefig(B / "synthese/fig_lien_2025_26.png", dpi=110, bbox_inches="tight"); print(B / "synthese/fig_lien_2025_26.png")
