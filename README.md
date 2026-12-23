# A dust emission scheme for Bodélé (Chad): satellite-based sources, wrong amount

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25277627.svg)](https://doi.org/10.5281/zenodo.25277627)

**Question.** Can a dust emission scheme built from satellite observations of the sources (instead of soil maps) fix the
misplaced sources of the AFWA scheme in WRF-Chem, and give the right amount of desert dust in N'Djamena PM2.5?

**Report:** [`report/report.md`](report/report.md). Companion to
the [report on desert dust in N'Djamena PM2.5](https://doi.org/10.5281/zenodo.25018306), version 2.0.0.

## The scheme

Dust flux = C × S × U³ (1 + Ut/U) (1 − Ut²/U²) when the 10 m wind U exceeds Ut and the soil is dry, where

- **S** is a source map from dust onsets seen by SEVIRI (daytime; map A, 2022–2025, used by all the tests);
- **Ut** = 9.2 m/s is the ERA5 wind threshold at the onsets (9.9 m/s for the WRF wind);
- **C** comes from a MODIS mass budget of the dust leaving the Bodélé area.

There is no clay, roughness or vegetation dependence.

## Main results

- **Where:** without a transport model, our sources (Bodélé first, the area north of Faya-Largeau weak) agree better with the satellites than those of the AFWA and GOCART source maps, but the agreement is modest
  (+0.36 with SEVIRI, which also served to build the map; +0.21 with MODIS, in a check added afterwards). An independent MODIS map does not confirm our map by the rule set in advance, and inside WRF-Chem
  the contrast between Bodélé and its surroundings is not closer to MODIS than with AFWA.
- **When:** the timing of uplift follows the satellites, and WRF-Chem puts the dust days in N'Djamena at the right time in the two windows with dust episodes, as well as AFWA does but not better.
  The link between Bodélé and N'Djamena is visible, but whether it passes the rules set in advance depends on how the airport reports are read
  (+0.45, +0.37 or +0.30, threshold 0.4): not established.
- **How much:** failure. In WRF-Chem 4.7.1, the dust is far too low: 10 to 15 times over the source against CALIPSO by day (16 to 47 times against MODIS, which counts all aerosols), 9 to 35 times in N'Djamena in the two windows with dust episodes.
  Part of the reason is the mass budget: tested inside the model, it underestimates the emission 7 to 14 times (the satellite passes before most of the dust has left the source area, the wind used is too weak for the dust layer, and the assumed optics add a factor of about 1.7). Even with a trial correction of C (× 9.8) and CAMS dust at the domain boundaries, the observed desert share is not reached in March 2021.
- **From where:** the share of N'Djamena's dust that comes from Bodélé is not known. With back-trajectories it goes from 34 to 86 % when the arrival point or the edge of the Bodélé area is moved by 0.5 to 1.5°.

**Version 2.0.0** replaces versions 1.0.0 and 1.0.1. The main change is the definition of a dust day at the airport (dust seen between 09 and 16 UTC), which gives an observed
desert share of **35 to 71 %** of PM2.5 from November to March, instead of 46 to 71 %. The clock of the PM2.5 series was also rebuilt. The scheme, the source maps, the calibration and
the main conclusion do not change. Section 10 of the report lists all the changes. The superseded scripts and results are in `archive_v1/`: do not use their numbers.

## Contents

| Folder | Content |
|---|---|
| `report/` | the report (English) and its 16 figures |
| `scripts/` | Python and shell scripts (comments mostly in French); the report says which script makes each figure. In the older scripts and their results, the area north of Faya-Largeau is called "Djourab", a wrong name. `scripts/controles/`: the checks made during the audit and after the independent review |
| `synthese/` | tables and results used in the text (CSV, TXT, NumPy), including the source maps (`carte_sources_1deg_*.npy`) and the hourly dust of the model at N'Djamena (`poussiere_wrf_horaire.csv`) |
| `runs_maison/` | small result tables of the WRF-Chem runs (twin test) |
| `archive_v1/` | superseded scripts, results and figures of versions 1.0.0 and 1.0.1 |
| `wrf/` | the change to WRF-Chem 4.7.1 (`our_scheme.patch`) and the namelists of the March 2021 runs |
| `PLAN_SUITE.md` | the dated working log (in French): the rules of each test were written there before the calculation |
| `donnees/`, `fenetres.csv` | US Embassy PM2.5 series (clock corrected), N'Djamena airport reports (NOAA ISD, `donnees/isd/ndjamena_complet/`; METAR archive of the Iowa Environmental Mesonet, `metar_fttj.csv`), list of the ten two-week windows |

## Data not included

All the input data are public. The Embassy PM2.5 series and the N'Djamena airport reports are included, so the observed desert share can be recomputed
(`scripts/fourchette_observee_v3.py`). The other inputs are not redistributed here because of their size: SEVIRI Dust RGB images (EUMETSAT, EUMETView),
ERA5 and CAMS EAC4 (Copernicus), MODIS aerosol optical depth (NASA GIBS), CALIPSO Level 2 aerosol profiles V5-00 (NASA ASDC), the Faya-Largeau airport reports
(NOAA ISD, `CDI0000FTTY`) and GHCNh, the soil map of Parajuli and Zender (2017), the WRF geography file (`geo_em`) and the WRF-Chem outputs (several tens of GB).
Figures 2, 8, 10, 11, 12, 13 and 14 can be remade from the repository alone.

## Run the analyses

These commands need only this repository (Python 3 with NumPy, pandas, SciPy and Matplotlib), a few seconds each, from the root folder:

```bash
python scripts/fourchette_observee_v3.py     # observed desert share (Section 3)
python scripts/parts_wrf_v3.py               # share in the model (Sections 7 and 8)
python scripts/lien_origine_v3.py            # link and origin of the air (Section 6)
python scripts/figures_observation_v3.py     # Figures 2, 8, 10 and 11
python scripts/figure_bilan_nuit_en.py       # Figure 12
python scripts/figure_verif_calipso_en.py    # Figure 13
python scripts/figure_bords_v3.py F2         # Figure 14 (F1: Figure 14b, F3: Figure 14c)
```

Results and figures are written in `synthese/`; the figures of the report are copies of them.

## Data credits

Contains modified Copernicus Climate Change Service information (ERA5) and Copernicus Atmosphere Monitoring Service information (CAMS) [2026];
neither the European Commission nor ECMWF is responsible for any use of this information. SEVIRI images © EUMETSAT.
US Embassy PM2.5: US Department of State, AirNow programme; OpenAQ (openaq.org); official 2021 file: Yarber (2025), doi:10.5281/zenodo.16455539 (CC BY 4.0).
Airport reports: NOAA NCEI (ISD, GHCNh) and the Iowa Environmental Mesonet (Iowa State University). MODIS and CALIPSO: NASA.
The MIT licence covers the code and the tables made here, not the third-party data.

## Licence and citation

MIT licence. Please cite with the information in [`CITATION.cff`](CITATION.cff).
