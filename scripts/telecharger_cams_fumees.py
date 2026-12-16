"""CAMS EAC4 au point de N'Djamena (même boîte que cams_periode.py) : AOD par espèce, saisons sèches 2020-21 à 2024-25 (11/12/2026).
Clé lue dans ~/.cdsapirc (jamais affichée). -> donnees/cams_fumees/cams_eac4_especes_<saison>.nc"""
import socket, urllib3.util.connection
urllib3.util.connection.allowed_gai_family = lambda: socket.AF_INET
from pathlib import Path
import cdsapi
D = Path(__file__).resolve().parents[1] / "donnees/cams_fumees"
cle = [l.split(":", 1)[1].strip() for l in Path.home().joinpath(".cdsapirc").read_text().splitlines() if l.startswith("key")][0]
c = cdsapi.Client(url="https://ads.atmosphere.copernicus.eu/api", key=cle, quiet=True)
for s in range(2020, 2025):
    out = D / f"cams_eac4_especes_{s}-{str(s + 1)[2:]}.nc"
    if out.exists(): print(out.name, "déjà là", flush=True); continue
    c.retrieve("cams-global-reanalysis-eac4", {
        "variable": ["organic_matter_aerosol_optical_depth_550nm", "black_carbon_aerosol_optical_depth_550nm",
                     "sulphate_aerosol_optical_depth_550nm", "sea_salt_aerosol_optical_depth_550nm",
                     "dust_aerosol_optical_depth_550nm", "total_aerosol_optical_depth_550nm"],
        "date": [f"{s}-11-01/{s + 1}-03-31"],
        "time": ["00:00", "03:00", "06:00", "09:00", "12:00", "15:00", "18:00", "21:00"],
        "area": [12.6, 14.5, 11.6, 15.5], "data_format": "netcdf"}, str(out))
    print(out.name, "OK", flush=True)
print("fini", flush=True)
