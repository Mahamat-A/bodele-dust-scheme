"""Lecture GHCNh (NOAA, remplace ISD depuis 2025) et indicateurs journaliers METAR de jour (06–18 UTC) — 11/12/2026.
jours(station) -> DataFrame journalier : n, vis_min (hors pluie/brouillard), vis_min_tous, pous_code, vis_basse, pous, ff."""
from pathlib import Path
import numpy as np, pandas as pd
B = Path(__file__).resolve().parents[1]
STRICT = {6, 7, 8, 9, 30, 31, 32, 33, 34, 35}
def code(s):
    s = s.map(lambda x: str(x) if pd.notna(x) else "").str.split(":").str[-1]      # colonne entièrement vide (Faya) : float NaN
    return pd.to_numeric(s, errors="coerce")
def lire(station):
    fs = sorted((B / "donnees/ghcnh").glob(f"GHCNh_{station}_20*.psv"))
    m = pd.concat([pd.read_csv(f, sep="|", usecols=["DATE", "visibility", "visibility_Quality_Code", "wind_speed", "pres_wx_MW1", "pres_wx_MW2", "pres_wx_MW3"],
                               dtype=str, low_memory=False) for f in fs])
    m["t"] = pd.to_datetime(m.DATE); m = m.drop_duplicates("t").set_index("t").sort_index()
    m["vis"] = pd.to_numeric(m.visibility, errors="coerce"); m["ff"] = pd.to_numeric(m.wind_speed, errors="coerce")
    W = pd.concat([code(m[c]) for c in ("pres_wx_MW1", "pres_wx_MW2", "pres_wx_MW3")], axis=1)
    m["code_pous"] = W.isin(STRICT).any(axis=1)
    m["pluie_brouillard"] = ((W >= 40) & (W <= 99) & ~W.isin(STRICT)).any(axis=1)
    return m
def jours(station):
    m = lire(station); j = m[(m.index.hour >= 6) & (m.index.hour <= 18)]
    sec = j[~j.pluie_brouillard]
    d = pd.DataFrame({"n": j.vis.resample("D").count(),
                      "vis_min": sec.vis.resample("D").min(),
                      "vis_min_tous": j.vis.resample("D").min(),
                      "pous_code": j.code_pous.astype(int).resample("D").max().astype(bool),
                      "vis_basse": ((sec.vis <= 5)).astype(int).resample("D").max().reindex(j.vis.resample("D").count().index).fillna(0).astype(bool),
                      "ff": j.ff.resample("D").mean()})
    d["pous"] = d.pous_code | d.vis_basse
    return d
