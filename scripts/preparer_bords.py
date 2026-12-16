"""Expérience « bords seuls » F1 / F2 (accord de l'auteur le 14/12/2026 : « oui lance F1 et F2 ») : prépare runs_bords/<nom>/wrf exactement
comme F3 (13/12) — copies des wrfinput / wrfbdy de la simulation maison, mêmes liens vers les fichiers de WRF, namelist maison avec SEULEMENT
dust_alpha = 0, chem_in_opt = 1, 1, 0 et have_bcs_chem = .true. pour d01 — puis écrit la poussière CAMS (ecrire_bords_cams.py) et contrôle
la colonne initiale à N'Djamena (WRF contre CAMS entre le sol et le sommet de WRF, écart toléré 2 %).
  preparer_bords.py NOM   (2020-21_propre ou 2020-21_poussiere)"""
import os, re, shutil, subprocess, sys
from pathlib import Path
import numpy as np, netCDF4, xarray as xr

B = Path(__file__).resolve().parents[1]; nom = sys.argv[1]; G = 9.81
src = B / f"runs_maison/{nom}/wrf"; dst = B / f"runs_bords/{nom}/wrf"; ref = B / "runs_bords/2021-22_propre/wrf"
dst.mkdir(parents=True, exist_ok=False)
for e in ref.iterdir():                                   # mêmes liens que F3 (tables de WRF, wrf.exe de WRF-Chem-maison)
    if e.is_symlink():
        os.symlink(os.readlink(e), dst / e.name)
for f in ("wrfinput_d01", "wrfinput_d02", "wrfbdy_d01", "iofields_A.txt", "gardien_memoire.sh"):
    shutil.copy2(src / f, dst / f)
nl = (src / "namelist.input").read_text()
nl2 = re.sub(r"(\bdust_alpha\s*=\s*)[\d.]+", r"\g<1>0.0", nl)
nl2 = re.sub(r"(\bchem_in_opt\s*=\s*)[^\n]*", r"\g<1>1, 1,     0,", nl2)
nl2 = re.sub(r"(\bhave_bcs_chem\s*=\s*)[^\n]*", r"\g<1>.true., .false., .false.,", nl2)
diff = [(a, b) for a, b in zip(nl.splitlines(), nl2.splitlines()) if a != b]
assert len(diff) == 3, diff
(dst / "namelist.input").write_text(nl2); (dst / "namelist.input.complet").write_text(nl2)
print("namelist : 3 lignes changées :", *[b.strip() for a, b in diff], sep="\n  ")
r = subprocess.run([sys.executable, "-W", "ignore", str(B / "scripts/ecrire_bords_cams.py"), str(dst), nom, str(src)], capture_output=True, text=True)
print(r.stdout[-1500:], r.stderr[-1500:]); assert r.returncode == 0

# contrôle : colonne initiale à N'Djamena
ND = (12.1348, 15.0557)
with netCDF4.Dataset(dst / "wrfinput_d01") as d:
    la, lo = d["XLAT"][0], d["XLONG"][0]; j, i = np.unravel_index(((la - ND[0]) ** 2 + (lo - ND[1]) ** 2).argmin(), la.shape)
    mu = float(d["MU"][0, j, i] + d["MUB"][0, j, i]); dnw = -np.asarray(d["DNW"][0]); ptop = float(d["P_TOP"][0])
    q = sum(np.asarray(d[f"DUST_{n}"][0, :, j, i]) for n in range(1, 6))
    col_w = float((q * 1e-9 * dnw * mu / G).sum()) * 1e3; psfc = mu + ptop                       # g/m²
    t0 = "".join(np.asarray(d["Times"][0]).astype(str)).replace("_", " ")
c = xr.open_dataset(B / f"donnees/cams_poussiere_3d/cams_eac4_pous3d_{nom}.nc").sel(valid_time=t0)
s = c.interp(latitude=float(la[j, i]), longitude=float(lo[j, i]))                               # bilinéaire, comme l'écriture
p = s.pressure_level.values * 100; o = np.argsort(p); p = p[o]
qc = sum(s[v].values[o] for v in ("aermr04", "aermr05", "aermr06"))
pp = np.linspace(ptop, psfc, 2000); col_c = float(np.trapezoid(np.interp(np.log(pp), np.log(p), qc), pp) / G) * 1e3
ecart = col_w / col_c - 1
print(f"contrôle colonne initiale N'Djamena ({t0}) : WRF {col_w:.3f} g/m² ; CAMS {col_c:.3f} g/m² ; écart {100 * ecart:+.1f} %")
assert abs(ecart) <= 0.02, "écart > 2 % : ne pas lancer"
print("PRÊT", dst)
