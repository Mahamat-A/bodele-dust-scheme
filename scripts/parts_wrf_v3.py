"""Desert share at N'Djamena in WRF-Chem and in the observation, on EXACTLY the same hours, with version 3 of the observed range (22/12/2026).
Replaces parts_wrf_memes_heures.py (version 1.0.1). What changes: clock of the Embassy series, observed range (fourchette_v3_jours.csv), and the
high aerodynamic factor (0.86 instead of 0.97, which assumed a size distribution inconsistent with the optics; report on PM2.5 v2.0, Section 5.2).
Simulated dust PM2.5 = f x rho x DUST_1 (d02 cell of the Embassy, lowest level), f = 0.57 / 0.72 / 0.86.
Measurement: hours without quality flag, plus flagged hours (ceiling, isolated peak, invalid in the official file) if a report within 1 hour gives a visibility <= 5 km.
Test (rule of 08/12/2026): passed if the simulated and observed ranges overlap. Rule of 13/12/2026: boundaries + one common factor on C must pass in at least 2 of the
3 windows; rule of 15/12/2026: if the verdict changes from one variant of the observation to another, it is "not established".
The hourly dust of the runs is read from synthese/poussiere_wrf_horaire.csv ; if this file is removed, it is remade from the wrfout files (tens of GB, not in the repository).
Outputs: synthese/parts_wrf_v3.txt, synthese/poussiere_wrf_horaire.csv, synthese/parts_wrf_v3_jours.csv"""
import glob, sys
from pathlib import Path
import numpy as np, pandas as pd
B = Path(__file__).resolve().parents[1]; S = B / "synthese"; sys.path.insert(0, str(B / "scripts")); import fourchette_observee_v3 as f3
F = (0.57, 0.72, 0.86); ND = (12.1348, 15.0557)
W = {"F1": ("2020-21_propre", "2021-01-06", "2021-01-19", 9.8), "F2": ("2020-21_poussiere", "2021-03-18", "2021-03-31", 6.8), "F3": ("2021-22_propre", "2021-12-19", "2022-01-01", 14.3)}
def dust1(run):
    import netCDF4
    rows = []
    for f in sorted(glob.glob(str(run / "wrfout_d02_*"))):
        with netCDF4.Dataset(f) as d:
            la, lo = d["XLAT"][0], d["XLONG"][0]; j, i = np.unravel_index(((la - ND[0]) ** 2 + (lo - ND[1]) ** 2).argmin(), la.shape); s = (slice(None), 0, j, i)
            p = d["P"][s] + d["PB"][s]; T = (d["T"][s] + 300) * (p / 1e5) ** 0.2857; r = p / (287.0 * T * (1 + 0.61 * d["QVAPOR"][s]))
            t = pd.to_datetime(["".join(x.astype(str)).replace("_", " ") for x in d["Times"][:]]); rows.append(pd.DataFrame({"d1": np.asarray(d["DUST_1"][s] * r), "d2": np.asarray(d["DUST_2"][s] * r)}, index=t))
    x = pd.concat(rows); return x[~x.index.duplicated()]
fic = S / "poussiere_wrf_horaire.csv"
if not fic.exists() and glob.glob(str(B / "runs_maison/2020-21_propre/wrf/wrfout_d02_*")):
    X = []
    for n, (w, a, b, _) in W.items():
        c = {f"{k}_{q}": v for k, r in (("scheme", "runs_maison"), ("boundaries", "runs_bords"), ("afwa", "runs_v2")) for q, v in dust1(B / r / w / "wrf").items()}
        x = pd.DataFrame(c)[a:b]; x.insert(0, "window", n); X.append(x)
    pd.concat(X).round(5).to_csv(fic, index_label="utc")
M = pd.read_csv(fic, index_col=0, parse_dates=True)
a0 = f3.a0[~f3.a0.index.duplicated()]; ok0 = (a0.qc == 0).values; g_ = pd.Series(f3.conf, index=f3.a0.index)[~f3.a0.index.duplicated()].values
tout_ = a0.pm25[ok0 | g_].clip(upper=985); OBS = {"same hours as the observed range": tout_, "same, valid days only": tout_, "flagged hours left out": a0.pm25[ok0]}
d = f3.jours(); dq = f3.jours(False); midi, cl6 = f3.indice(9, 16), f3.clair(6, 18, 6)
def rng(dd, lo, hi, a, b): return 100 * lo[a:b].sum() / dd.pm[a:b].sum(), 100 * hi[a:b].sum() / dd.pm[a:b].sum()
low, up = f3.basse(d, midi)[2], f3.haute(d, cl6)[2]
VAR = {"reference": (d, low, up), "flagged hours left out": (dq, f3.basse(dq, midi)[2], f3.haute(dq, cl6)[2]), "METAR reports only": (d, f3.basse(d, f3.indice(9, 16, True))[2], f3.haute(d, f3.clair(6, 18, 6, True))[2]),
       "dust seen 06-16 UTC": (d, f3.basse(d, f3.indice(6, 16))[2], up), "dust seen 12-15 UTC": (d, f3.basse(d, f3.indice(12, 15))[2], up), "dust seen 06-18 UTC (old definition)": (d, f3.basse(d, f3.indice(6, 18), cl6)[2], up),
       "clear days: visibility >= 7 km": (d, low, f3.haute(d, f3.clair(6, 18, 7))[2])}
CAS = [("our scheme, C as calibrated", "scheme", 1, 0), ("AFWA", "afwa", 1, 0), ("boundaries only, no emission", "scheme", 0, 1), ("boundaries + C as calibrated", "scheme", 1, 1), ("boundaries + C x 9.8", "scheme", 9.8, 1), ("our scheme, C x twin factor of the window", "scheme", None, 0)]
L = ["Desert share of PM2.5 at N'Djamena: WRF-Chem (low / central / high, f = 0.57 / 0.72 / 0.86) and observation, same hours ; version 3 of the observed range, 22/12/2026"]; V = {}; JJ = []
for n, (w, a, b, tw) in W.items():
    m = M[M.window == n]
    for lab_o, o in OBS.items():
        s = m.join(o.rename("obs"), how="inner").dropna(subset=["obs"]); dd = d if lab_o.startswith("same") else dq; tous = lab_o.startswith("same hours")
        lo, hi = rng(*VAR["reference" if lab_o.startswith("same") else "flagged hours left out"], a, b); s = s if tous else s[s.index.normalize().isin(dd.index)]
        L.append(f"\n{n} ({a} to {b}), {lab_o} : observed {lo:.0f}-{hi:.0f} % ; {len(s)} hours, {int((s.obs >= 985).sum())} at 985 ug/m3 ; {len(dd[a:b])} valid days, {int(midi.reindex(dd[a:b].index).sum())} with dust at midday")
        for lab, col, k, bw in CAS:
            x = (tw if k is None else k) * s[f"{col}_d1"] + bw * s.boundaries_d1; r = [100 * f * x.sum() / s.obs.sum() for f in F]; V[(n, lab_o, lab)] = r
            L.append(f"   {lab:<44s} {r[0]:5.1f} / {r[1]:5.1f} / {r[2]:5.1f} %  {'overlaps' if r[2] >= lo and r[0] <= hi else 'does not overlap'}")
        q = s.resample("D").mean(numeric_only=True).dropna(); c = lambda y: f"{y.corr(q.obs):.2f}"
        L.append("   daily correlation with the measurement (bin 1) : our scheme " + c(q.scheme_d1) + " ; boundaries only " + c(q.boundaries_d1) + " ; boundaries + C x 9.8 " + c(9.8 * q.scheme_d1 + q.boundaries_d1) + " ; AFWA " + c(q.afwa_d1)
                 + " ; our scheme, bin 1 + 0.286 bin 2 (definition of version 1) " + c(q.scheme_d1 + 0.286 * q.scheme_d2))
        if tous:
            z = d[a:b]; j = pd.DataFrame({"window": n, "pm25": q.obs, "scheme_x9.8": 0.72 * 9.8 * q.scheme_d1, "boundaries": 0.72 * q.boundaries_d1, "afwa": 0.72 * q.afwa_d1}).join(z[[]].assign(dust=midi.reindex(z.index), low=low[a:b], high=up[a:b])); JJ.append(j)
            j["sum"] = j["scheme_x9.8"] + j.boundaries; k = j.dropna(subset=["low"]); dj = k[k.dust.astype(bool)]; cor = j.pm25.corr(j["sum"])
            L.append(f"   boundaries + C x 9.8, days inside the observed limits : {int(((k['sum'] >= k.low) & (k['sum'] <= k.high)).sum())} of {len(k)} ; on dust days {int(((dj['sum'] >= dj.low) & (dj['sum'] <= dj.high)).sum())} of {len(dj)}"
                     + f" ; dust days: simulated {dj['sum'].mean():.0f}, observed {dj.low.mean():.0f}-{dj.high.mean():.0f} ug/m3")
            if n == "F2": L += [f"      {t:%d/%m} simulated {r_['sum']:.0f} (boundaries {r_.boundaries:.0f}) ; observed {r_.low:.0f}-{r_.high:.0f} ; total PM2.5 {r_.pm25:.0f}" for t, r_ in k.iterrows()]
pd.concat(JJ).round(2).to_csv(S / "parts_wrf_v3_jours.csv", index_label="day")
L += ["", "Verdict of the overlap test for each reading of the observation (same hours, except the line without flagged hours)"]
for nom, (dd, lo_, hi_) in VAR.items():
    k = "flagged hours left out" if nom.startswith("flagged") else "same hours as the observed range"; t = []
    for lab in [c[0] for c in CAS[:5]]:
        res = []
        for n, (w, a, b, _) in W.items(): lo, hi = rng(dd, lo_, hi_, a, b); r = V[(n, k, lab)]; res.append(r[2] >= lo and r[0] <= hi)
        t.append(f"{lab.replace(', C as calibrated', '').replace(', no emission', '')} " + "".join("+" if x else "-" for x in res))
    L.append(f"   {nom:<40s} " + " ".join(f"{n} {rng(dd, lo_, hi_, *W[n][1:3])[0]:.0f}-{rng(dd, lo_, hi_, *W[n][1:3])[1]:.0f} %" for n in W) + "  |  F1 F2 F3 : " + " ; ".join(t))
txt = "\n".join(L); print(txt); (S / "parts_wrf_v3.txt").write_text(txt + "\n")
