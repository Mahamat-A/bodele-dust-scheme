"""Check made during the audit of 19/12/2026. section 5 : (1) parts Bodélé / Djourab des trois cartes (schema_hors_ligne.py) avec et sans le chevauchement
des boîtes (ligne 18,0 N comptée deux fois), sur toutes les fenêtres et sur les seules fenêtres de test ;
(2) tentative de reproduction de la ligne « Agreement with MODIS (where) » (+0,21 / −0,28 / −0,17), dont aucun script ni
sortie n'existe : Spearman entre cases de 1° de l'émission prévue (jours de test) et de l'AOD MODIS (moyenne, ou fréquence ≥ 0,5)."""
import glob, re, sys
from pathlib import Path
import numpy as np, pandas as pd, netCDF4, eccodes
from scipy.spatial import cKDTree
from scipy.stats import spearmanr
B = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(B / "scripts")); import modis_gibs
UT = 9.2
TEST = {"F1": ("2021-01-06", "2021-01-19"), "F2": ("2021-03-18", "2021-03-31"), "F3": ("2021-12-19", "2022-01-01"), "F7": ("2023-12-03", "2023-12-16"), "F9": ("2025-02-08", "2025-02-21")}
champs = {}
with open(B / "era5/era5_sfc_fenetres.grib", "rb") as f:
    while (g := eccodes.codes_grib_new_from_file(f)) is not None:
        nm = eccodes.codes_get(g, "shortName")
        if nm in ("10u", "10v", "swvl1"):
            t = pd.Timestamp(str(eccodes.codes_get(g, "dataDate")) + f"{eccodes.codes_get(g, 'dataTime'):04d}")
            champs[(nm, t)] = eccodes.codes_get_values(g).reshape(eccodes.codes_get(g, "Nj"), eccodes.codes_get(g, "Ni"))
        eccodes.codes_release(g)
elat, elon = np.linspace(28, 0, 113), np.linspace(0, 32, 129); ELA, ELO = np.meshgrid(elat, elon, indexing="ij")
dom = (ELA >= 10) & (ELA < 23) & (ELO >= 3) & (ELO < 26)
temps = sorted({t for (n, t) in champs if n == "10u" and ("10v", t) in champs and ("swvl1", t) in champs})
freq = np.load(B / "synthese/carte_sources_1deg_A5fen.npy"); iy = np.clip((ELA - 10).astype(int), 0, 12); ix = np.clip((ELO - 3).astype(int), 0, 22)
with netCDF4.Dataset(B / "runs_v3/2020-21_poussiere/wps/geo_em.d01.nc") as d:
    gl, go = np.asarray(d["XLAT_M"][0]), np.asarray(d["XLONG_M"][0]); erod = np.asarray(d["EROD"][0]).sum(0); argile = np.asarray(d["CLAYFRAC"][0])
_, k = cKDTree(np.c_[gl.ravel(), go.ravel()]).query(np.c_[ELA.ravel(), ELO.ravel()])
E_ = erod.ravel()[k].reshape(ELA.shape); A_ = argile.ravel()[k].reshape(ELA.shape)
CARTES = {"nous": np.where(dom, np.nan_to_num(freq[iy, ix]), 0.0), "AFWA": np.where(dom, E_ * 10 ** (13.6 * np.minimum(A_, 0.2) - 6), 0.0), "GOCART": np.where(dom, E_, 0.0)}
for n in CARTES: CARTES[n] = CARTES[n] / CARTES[n][CARTES[n] > 0].mean()
dans = lambda j, fen: any(pd.Timestamp(a) <= j <= pd.Timestamp(b) for a, b in fen.values())
cum_all = {n: 0 for n in CARTES}; cum_test = {n: 0 for n in CARTES}
for t in temps:
    U = np.hypot(champs[("10u", t)], champs[("10v", t)]); Q = np.where(U > UT, U ** 3 * (1 + UT / U) * (1 - (UT / np.maximum(U, 1e-6)) ** 2), 0.0); Q[champs[("swvl1", t)] > 0.10] = 0
    for n, S in CARTES.items():
        cum_all[n] = cum_all[n] + S * Q
        if dans(t.normalize(), TEST): cum_test[n] = cum_test[n] + S * Q
bx = lambda b: (ELA >= b[0]) & (ELA <= b[1]) & (ELO >= b[2]) & (ELO <= b[3])
mC, mD = bx((15.5, 18.0, 14.5, 19.5)), bx((17.8, 20.0, 17.0, 21.0)); mC2 = bx((15.5, 17.75, 14.5, 19.5))
print("(1) parts de l'émission (somme des points, comme schema_hors_ligne.py) :")
for n in CARTES:
    for lab, cu in (("toutes fenêtres", cum_all[n]), ("fenêtres de test seules", cum_test[n])):
        tot = cu.sum()
        print(f"   {n:7s} {lab:24s} complexe {100 * cu[mC].sum() / tot:5.1f} % ; Djourab {100 * cu[mD].sum() / tot:5.1f} % ; ligne 18,0 N commune {100 * cu[mC & mD].sum() / tot:4.1f} % ;"
              f" complexe sans cette ligne {100 * cu[mC2].sum() / tot:5.1f} %")
# (2) MODIS « where »
tab = modis_gibs.table(); sa = np.zeros((13, 23)); sn = np.zeros((13, 23)); sf = np.zeros((13, 23)); jours = set()
for f in sorted(glob.glob(str(B / "donnees/modis/*_DB_*.png"))):
    j = pd.Timestamp(re.search(r"(\d{4}-\d{2}-\d{2})", f).group(1))
    if not dans(j, TEST): continue
    a, la, lo, _, _ = modis_gibs.lire(f, tab); LA, LO = np.meshgrid(la, lo, indexing="ij")
    m = np.isfinite(a) & (LA >= 10) & (LA < 23) & (LO >= 3) & (LO < 26); cy, cx = (LA[m] - 10).astype(int), (LO[m] - 3).astype(int)
    np.add.at(sa, (cy, cx), a[m]); np.add.at(sn, (cy, cx), 1); np.add.at(sf, (cy, cx), a[m] >= 0.5); jours.add(j)
print(f"\n(2) MODIS, jours de test : {len(jours)} jours")
for crit, z in (("AOD moyenne", sa / np.maximum(sn, 1)), ("fréquence AOD ≥ 0,5", sf / np.maximum(sn, 1))):
    for nmin in (1, 200):
        ok = sn >= nmin; out = []
        for n in CARTES:
            s = np.zeros((13, 23)); np.add.at(s, ((ELA[dom] - 10).astype(int), (ELO[dom] - 3).astype(int)), cum_test[n][dom])
            out.append(f"{n} {spearmanr(s[ok], z[ok]).statistic:+.2f}")
        print(f"   {crit:22s} cases ≥ {nmin:3d} pixels-passages ({int(ok.sum())} cases) : " + " ; ".join(out))
