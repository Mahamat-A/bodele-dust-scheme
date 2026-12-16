"""Télécharge les profils d'aérosols CALIOP niveau 2 5 km (V5-00) qui passent au-dessus de 11–18,5 N, 13–20 E pendant F1, F2, F3
(vérification V4 du 14/12/2026). Recherche CMR publique ; téléchargement avec le jeton Earthdata de l'auteur (~/.earthdata_token, jamais affiché).
6 téléchargements en parallèle. -> donnees/calipso/*.hdf"""
import json, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
B = Path(__file__).resolve().parents[1]; DST = B / "donnees/calipso"
TOK = (Path.home() / ".earthdata_token").read_text().strip()
FEN = {"F1": ("2021-01-03", "2021-01-19"), "F2": ("2021-03-15", "2021-03-31"), "F3": ("2021-12-16", "2022-01-01")}


def get(arg):
    fn, u = arg; f = DST / u.rsplit("/", 1)[1]
    if f.exists() and f.stat().st_size > 1e6:
        return
    r = urllib.request.Request(u, headers={"Authorization": f"Bearer {TOK}"})
    with urllib.request.urlopen(r, timeout=600) as s, open(f.with_suffix(".part"), "wb") as o:
        while (blk := s.read(1 << 20)):
            o.write(blk)
    f.with_suffix(".part").rename(f); print(fn, f.name, round(f.stat().st_size / 1e6), "Mo", flush=True)


todo = []
for fn, (a, b) in FEN.items():
    q = (f"https://cmr.earthdata.nasa.gov/search/granules.json?collection_concept_id=C3551627908-LARC_CLOUD"
         f"&temporal={a}T00:00:00Z,{b}T23:59:59Z&bounding_box=13,11,20,18.5&page_size=200")
    for e in json.load(urllib.request.urlopen(q))["feed"]["entry"]:
        todo.append((fn, [l["href"] for l in e["links"] if l["href"].startswith("https") and l["href"].endswith(".hdf")][0]))
print(len(todo), "fichiers", flush=True)
with ThreadPoolExecutor(6) as ex:
    list(ex.map(get, todo))
print("fini")
