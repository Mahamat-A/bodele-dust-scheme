"""ERA5 (CDS) de la saison 2025-26 (1/11/2025 – 31/3/2026), test sur une saison jamais vue (11/12/2026).
Mêmes champs, zone et pas que era5_saisons_seches.py / era5_pl_cds_2req.py. Dossier À PART (era5/saison_2025-26), pour ne pas modifier
les résultats des 5 saisons. Clé lue dans ~/.cdsapirc, jamais affichée.  era5_2025_26.py sfc|pl"""
import socket, sys, time
from datetime import date, timedelta
from pathlib import Path
import urllib3.util.connection
urllib3.util.connection.allowed_gai_family = lambda: socket.AF_INET
from ecmwf.datastores import Client
SORTIE = Path(__file__).resolve().parents[1] / "era5/saison_2025-26"; SORTIE.mkdir(parents=True, exist_ok=True)
jeu = sys.argv[1]
dates = []; d = date(2025, 11, 1)
while d <= date(2026, 3, 31): dates.append(d.isoformat()); d += timedelta(days=1)
base = {"product_type": ["reanalysis"], "date": dates, "time": [f"{h:02d}:00" for h in range(0, 24, 3)], "area": [28, 0, 0, 32], "data_format": "grib"}
if jeu == "sfc":
    nom, req = "reanalysis-era5-single-levels", {**base, "variable": ["10m_u_component_of_wind", "10m_v_component_of_wind", "volumetric_soil_water_layer_1"]}
else:
    nom, req = "reanalysis-era5-pressure-levels", {**base, "variable": ["u_component_of_wind", "v_component_of_wind"], "pressure_level": ["850", "925"]}
rc = dict(l.split(":", 1) for l in Path.home().joinpath(".cdsapirc").read_text().splitlines() if ":" in l)
client = Client(url=rc["url"].strip(), key=rc["key"].strip(), progress=False, maximum_tries=5)
cible = SORTIE / f"{jeu}_2025-26.grib"
if cible.exists(): print("déjà là", cible.name); sys.exit()
for essai in range(1, 4):
    try:
        print(time.strftime("%H:%M:%S"), "demande", cible.name, len(dates), "jours", f"(essai {essai})", flush=True)
        client.retrieve(nom, req, str(cible.with_suffix(".part"))); cible.with_suffix(".part").rename(cible)
        print(time.strftime("%H:%M:%S"), "reçu", cible.name, f"{cible.stat().st_size / 1e6:.0f} Mo", flush=True); break
    except Exception as e:
        print(time.strftime("%H:%M:%S"), "erreur", str(e)[:200], flush=True); time.sleep(60)
