"""CAMS EAC4, poussière en 3D (3 classes, rapports de mélange kg/kg) + géopotentiel, niveaux de pression, zone du domaine WRF d01
(1–27 N, 1–31 E), toutes les 3 h, pour F1, F2, F3 (mise en route comprise) — bords et état initial de l'expérience « bords seuls » (13/12/2026).
Clé lue dans ~/.cdsapirc (jamais affichée). -> donnees/cams_poussiere_3d/cams_eac4_pous3d_<fenetre>.nc"""
import socket, urllib3.util.connection
urllib3.util.connection.allowed_gai_family = lambda: socket.AF_INET
from pathlib import Path
import cdsapi
D = Path(__file__).resolve().parents[1] / "donnees/cams_poussiere_3d"
cle = [l.split(":", 1)[1].strip() for l in Path.home().joinpath(".cdsapirc").read_text().splitlines() if l.startswith("key")][0]
c = cdsapi.Client(url="https://ads.atmosphere.copernicus.eu/api", key=cle, quiet=True)
FEN = {"2020-21_propre": "2021-01-03/2021-01-20", "2020-21_poussiere": "2021-03-15/2021-04-01", "2021-22_propre": "2021-12-16/2022-01-02"}
NIV = ["1", "2", "3", "5", "7", "10", "20", "30", "50", "70", "100", "150", "200", "250", "300", "400", "500", "600", "700",
       "800", "850", "900", "925", "950", "1000"]
for nom, dates in FEN.items():
    out = D / f"cams_eac4_pous3d_{nom}.nc"
    if out.exists() and out.stat().st_size > 1e6: print(out.name, "déjà là", flush=True); continue
    c.retrieve("cams-global-reanalysis-eac4", {
        "variable": ["dust_aerosol_0.03-0.55um_mixing_ratio", "dust_aerosol_0.55-0.9um_mixing_ratio",
                     "dust_aerosol_0.9-20um_mixing_ratio", "geopotential"],
        "pressure_level": NIV, "date": [dates],
        "time": ["00:00", "03:00", "06:00", "09:00", "12:00", "15:00", "18:00", "21:00"],
        "area": [27, 1, 1, 31], "data_format": "netcdf"}, str(out))
    print(out.name, "OK", round(out.stat().st_size / 1e6, 1), "Mo", flush=True)
print("fini", flush=True)
