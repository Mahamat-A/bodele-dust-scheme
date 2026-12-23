"""D'où vient la poussière OBSERVÉE à N'Djamena ? Rétrotrajectoires ERA5 + poussière observée (BAM + METAR), sans WRF ni C — 12/12/2026.
Règles écrites AVANT dans PLAN_SUITE.md (section du 12/12 soir).
Version 3 de l'observation (22/12/2026) : seuls les jours et les limites changent.
Sorties : synthese/origine_poussiere_observee_v3.txt, _{925,850}.csv, fig_origine_poussiere_observee.png
"""
import glob
from pathlib import Path
import numpy as np, pandas as pd, eccodes
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

B = Path(__file__).resolve().parents[1]
ND = (12.1348, 15.0557); R_T = 6371e3; DT = 900.0; NPAS = int(72 * 3600 / DT)
BOX = (15.5, 18.0, 14.5, 19.5); CLASSES = ["Bodélé", "stagnant", "Est", "Nord", "Sud-Ouest"]

W = {}
for f in sorted(glob.glob(str(B / "era5/saisons_seches/pl2_*.grib"))):
    with open(f, "rb") as fh:
        while True:
            g = eccodes.codes_grib_new_from_file(fh)
            if g is None: break
            nm, lev = eccodes.codes_get(g, "shortName"), eccodes.codes_get(g, "level")
            if nm in ("u", "v") and lev in (925, 850):
                t = pd.Timestamp(str(eccodes.codes_get(g, "dataDate")) + f"{eccodes.codes_get(g, 'dataTime'):04d}")
                W[(nm, lev, t)] = eccodes.codes_get_values(g).reshape(eccodes.codes_get(g, "Nj"), eccodes.codes_get(g, "Ni")).astype(np.float32)
            eccodes.codes_release(g)
TW = {lev: pd.DatetimeIndex(sorted(t for (c, l, t) in W if c == "u" and l == lev and ("v", lev, t) in W)) for lev in (925, 850)}


def vent(lev, t, la, lo):
    T = TW[lev]; k = T.searchsorted(t, side="right") - 1
    if k < 0 or k + 1 >= len(T) or (T[k + 1] - T[k]) > pd.Timedelta(hours=3): return None
    f = (t - T[k]) / (T[k + 1] - T[k])
    fi = (28 - la) / 0.25; fj = lo / 0.25; i = np.floor(fi).astype(int); j = np.floor(fj).astype(int)
    ok = (i >= 0) & (i < 112) & (j >= 0) & (j < 128); i, j = np.clip(i, 0, 111), np.clip(j, 0, 127); di, dj = fi - i, fj - j
    out = []
    for c in ("u", "v"):
        a = (1 - f) * W[(c, lev, T[k])] + f * W[(c, lev, T[k + 1])]
        v = (1 - di) * (1 - dj) * a[i, j] + (1 - di) * dj * a[i, j + 1] + di * (1 - dj) * a[i + 1, j] + di * dj * a[i + 1, j + 1]
        out.append(np.where(ok, v, np.nan))
    return out


def retro(lev, t0):
    """Rétrotrajectoire 72 h (Heun, pas −15 min). Renvoie (classe, chemin) ou None si les vents manquent."""
    la, lo = np.array([ND[0]]), np.array([ND[1]]); t = t0; chemin = [(ND[0], ND[1])]
    for _ in range(NPAS):
        v1 = vent(lev, t, la, lo)
        if v1 is None: return None
        if not np.isfinite(v1[0][0]): break
        la1 = la - np.degrees(v1[1] * DT / R_T); lo1 = lo - np.degrees(v1[0] * DT / (R_T * np.cos(np.radians(la))))
        v2 = vent(lev, t - pd.Timedelta(seconds=DT), la1, lo1)
        if v2 is None: return None
        if not np.isfinite(v2[0][0]): la, lo = la1, lo1; chemin.append((la[0], lo[0])); break
        la = la - np.degrees(0.5 * (v1[1] + v2[1]) * DT / R_T)
        lo = lo - np.degrees(0.5 * (v1[0] + v2[0]) * DT / (R_T * np.cos(np.radians(la))))
        t = t - pd.Timedelta(seconds=DT); chemin.append((la[0], lo[0]))
    c = np.array(chemin)
    if ((c[:, 0] >= BOX[0]) & (c[:, 0] <= BOX[1]) & (c[:, 1] >= BOX[2]) & (c[:, 1] <= BOX[3])).any(): k = "Bodélé"
    elif (R_T / 1e3 * np.hypot(np.radians(c[:, 0] - ND[0]), np.radians(c[:, 1] - ND[1]) * np.cos(np.radians(ND[0])))).max() < 300: k = "stagnant"
    elif c[-1, 1] >= 19: k = "Est"
    elif c[-1, 0] >= 15: k = "Nord"
    else: k = "Sud-Ouest"
    return k, c


# jours et limites de la fourchette observée version 3 (22/12/2026)
fv2 = pd.read_csv(B / "synthese/fourchette_v3_jours.csv", index_col=0, parse_dates=True)
lien = pd.read_csv(B / "synthese/lien_ndjamena_v3.csv", index_col=0, parse_dates=True)
J = pd.DataFrame({"bas": fv2.desert_bas, "haut": fv2.desert_haut}).join(lien[["E1"]], how="left")
res, chemins = {}, {lev: {k: [] for k in CLASSES} for lev in (925, 850)}
for lev in (925, 850):
    rows = []
    for j in J.index:
        cl = []
        for h in (6, 9, 12, 15):
            r = retro(lev, j + pd.Timedelta(hours=h))
            if r is not None:
                cl.append(r[0])
                if len(chemins[lev][r[0]]) < 60 and h == 12: chemins[lev][r[0]].append(r[1])
        if not cl: continue
        rows.append({"t": j, **{k: cl.count(k) / len(cl) for k in CLASSES}, "n": len(cl)})
    res[lev] = pd.DataFrame(rows).set_index("t").join(J)
    res[lev].to_csv(B / f"synthese/origine_poussiere_observee_v3_{lev}.csv", index_label="t")

L = [f"Origine de la poussière observée à N'Djamena (rétrotrajectoires ERA5 72 h) — {pd.Timestamp.now():%d/%m/%Y %H:%M}"]
for lev in (925, 850):
    D = res[lev]
    for nom, per in (("décembre–mars", D.index.month.isin([12, 1, 2, 3])), ("novembre (à part)", D.index.month == 11)):
        d = D[per].dropna(subset=["bas"])
        tb, th = (d[CLASSES].mul(d.bas, axis=0)).sum(), (d[CLASSES].mul(d.haut, axis=0)).sum()
        L.append(f"[{lev} hPa, {nom}, {len(d)} jours] part de la poussière observée (borne basse / haute) et part des lâchers :")
        for k in CLASSES:
            dom = d[d[k] >= 0.75]
            L.append(f"   {k:10s} {100 * tb[k] / tb.sum():5.1f} % / {100 * th[k] / th.sum():5.1f} %  | lâchers {100 * d[k].mean():5.1f} % | "
                     f"jours dominés {len(dom):3d}, poussière moyenne {dom.bas.mean():6.1f} µg/m³ (haute {dom.haut.mean():6.1f})")
        if lev == 925 and nom == "décembre–mars":
            dom = {k: d[d[k] >= 0.75].bas.mean() for k in CLASSES}
            p1 = max(dom, key=lambda k: -np.inf if np.isnan(dom[k]) else dom[k]) == "Bodélé"
            p2 = tb["Est"] / tb.sum() >= 0.20
            b = d[d["Bodélé"] >= 0.75]; a1, a0 = b[b.E1 > 0].bas.mean(), b[b.E1 == 0].bas.mean()
            p3 = a1 > a0
            L += [f"P1 jours « Bodélé » les plus poussiéreux : {'OUI' if p1 else 'NON'} ({', '.join(f'{k} {v:.0f}' for k, v in dom.items())})",
                  f"P2 « Est » ≥ 20 % de la poussière observée : {'OUI' if p2 else 'NON'} ({100 * tb['Est'] / tb.sum():.0f} %)",
                  f"P3 jours « Bodélé » : E1 > 0 {a1:.0f} µg/m³ ({(b.E1 > 0).sum()} j) contre E1 = 0 {a0:.0f} ({(b.E1 == 0).sum()} j) → {'OUI' if p3 else 'NON'}"]
print("\n".join(L)); (B / "synthese/origine_poussiere_observee_v3.txt").write_text("\n".join(L) + "\n")

# --- figure : chemins (925 hPa, 12 UTC, 60 par classe) et parts
col = {"Bodélé": "#1f4e79", "stagnant": "#8c8c8c", "Est": "#d4531a", "Nord": "#e0a030", "Sud-Ouest": "#5a9e6f"}
fig, ax = plt.subplots(1, 2, figsize=(13.5, 5.2), gridspec_kw={"width_ratios": [1.25, 1]})
for k in CLASSES:
    for c in chemins[925][k]: ax[0].plot(c[:, 1], c[:, 0], color=col[k], lw=0.6, alpha=0.5)
    ax[0].plot([], [], color=col[k], lw=2, label=k)
ax[0].add_patch(plt.Rectangle((BOX[2], BOX[0]), BOX[3] - BOX[2], BOX[1] - BOX[0], fill=False, ec="k", lw=1.4))
ax[0].plot(ND[1], ND[0], "k*", ms=12); ax[0].set_xlim(0, 32); ax[0].set_ylim(0, 28); ax[0].grid(alpha=0.3)
ax[0].set_xlabel("longitude (°E)"); ax[0].set_ylabel("latitude (°N)"); ax[0].legend(fontsize=8, loc="lower left")
ax[0].set_title("72 h back-trajectories from N'Djamena (925 hPa, 12 UTC, sample)", fontsize=10)
D = res[925]; d = D[D.index.month.isin([12, 1, 2, 3])].dropna(subset=["bas"])
tb, th = (d[CLASSES].mul(d.bas, axis=0)).sum(), (d[CLASSES].mul(d.haut, axis=0)).sum(); x = np.arange(len(CLASSES))
ax[1].bar(x - 0.2, 100 * d[CLASSES].mean(), 0.38, color="#bfbfbf", label="share of air (releases)")
ax[1].bar(x + 0.2, 100 * tb / tb.sum(), 0.38, color=[col[k] for k in CLASSES], label="share of observed dust (lower limit)")
ax[1].plot(x + 0.2, 100 * th / th.sum(), "kD", ms=5, label="share of observed dust (upper limit)")
ax[1].set_xticks(x); ax[1].set_xticklabels(CLASSES); ax[1].set_ylabel("%"); ax[1].grid(axis="y", alpha=0.3); ax[1].legend(fontsize=8)
ax[1].set_title(f"Dec–Mar 2020-21 to 2024-25 ({len(d)} days), 925 hPa", fontsize=10)
fig.tight_layout(); fig.savefig(B / "synthese/fig_origine_poussiere_observee_v3.png", dpi=130); print(B / "synthese/fig_origine_poussiere_observee_v3.png")
