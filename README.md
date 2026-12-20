# A dust emission scheme for Bodélé (Chad): right sources, wrong amount

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25277627.svg)](https://doi.org/10.5281/zenodo.25277627)

**Question.** Can a dust emission scheme built from satellite observations of the sources (instead of soil maps) fix the
misplaced sources of the AFWA scheme in WRF-Chem, and give the right amount of desert dust in N'Djamena PM2.5?

**Report:** [`report/report.md`](report/report.md). Follow-up to
[report v1.0.0](https://doi.org/10.5281/zenodo.25018307) on desert dust in N'Djamena PM2.5 (all versions, with errata: [doi:10.5281/zenodo.25018306](https://doi.org/10.5281/zenodo.25018306)).

## The scheme

Dust flux = C × S × U³ (1 + Ut/U) (1 − Ut²/U²) when the 10 m wind U exceeds Ut and the soil is dry, where

- **S** is a source map from dust onsets seen by SEVIRI (daytime; map A, 2022–2025, used by all the tests);
- **Ut** = 9.2 m/s is the ERA5 wind threshold at the onsets (9.9 m/s for the WRF wind);
- **C** comes from a MODIS mass budget of the dust leaving the Bodélé area.

There is no clay, roughness or vegetation dependence.

## Main results

- **Where:** the sources are well placed (Bodélé first, Djourab weak), better than with the AFWA and GOCART source maps
  (SEVIRI, and MODIS in a check added afterwards). An independent MODIS map does not confirm our map by the rule set in advance.
- **When:** the timing of uplift follows the satellites, and WRF-Chem puts the dust days in N'Djamena at the right time.
  But the link with N'Djamena set in advance is weaker than expected (+0.37, threshold 0.4); the new 2025-26 season is consistent with it, with reservations.
- **How much:** failure. In WRF-Chem 4.7.1, the dust is far too low: about ten times over the source, 10 to 100 times in N'Djamena.
  Even with CAMS dust at the domain boundaries,
  the observed desert share is not reached in March 2021. About half of the dust reaching N'Djamena arrives with air from the east,
  a region missing from the map.
- **Correction of report v1.0.0:** desert dust makes up **46 to 71 %** of dry-season PM2.5, not 39 to 67 %.
  Section 10 of the report lists all the corrections, including those of this version (1.0.1).

**Version 1.0.1** (December 2026) corrects version 1.0.0 after an independent audit: observed desert share 43–70 → 46–71 %
(clock of the Embassy data, storm hours at the monitor ceiling), several numbers and one verdict wrongly reported, and a more complete list of the decisions
made after seeing results. The main conclusions do not change. Details: Section 10 of the report.
In `synthese/`, `parts_wrf_memes_heures.txt` (same hours as the measurement) replaces the F2 shares of `criteres9_v2.txt`, which use the hours without quality flag.

## Contents

| Folder | Content |
|---|---|
| `report/` | the report (English) and its 16 figures |
| `scripts/` | Python and shell scripts (comments in French); the report says which script makes each figure |
| `synthese/` | tables and results used in the text (CSV, TXT, NumPy), including the source maps (`carte_sources_1deg_*.npy`) |
| `runs_bords/`, `runs_maison/` | small result tables of the WRF-Chem runs (boundary experiment, twin test) |
| `wrf/` | the change to WRF-Chem 4.7.1 (`our_scheme.patch`) and the namelists of the March 2021 runs |
| `PLAN_SUITE.md` | the dated working log (in French): the rules of each test were written there before the calculation |
| `donnees/`, `fenetres.csv` | US Embassy PM2.5 series (clock corrected), N'Djamena airport reports (NOAA ISD, `donnees/isd/ndjamena_complet/`; METAR archive of the Iowa Environmental Mesonet, `metar_fttj.csv`), list of the ten two-week windows |

## Data not included

All the input data are public. The Embassy PM2.5 series and the N'Djamena airport reports are included, so the observed desert share can be recomputed
(`scripts/fourchette_observee_v2.py`). The other inputs are not redistributed here because of their size: SEVIRI Dust RGB images (EUMETSAT, EUMETView),
ERA5 and CAMS EAC4 (Copernicus), MODIS aerosol optical depth (NASA GIBS), CALIPSO Level 2 aerosol profiles V5-00 (NASA ASDC), the Faya-Largeau airport reports
(NOAA ISD, `CDI0000FTTY`) and GHCNh, the soil map of Parajuli and Zender (2017), the WRF geography file (`geo_em`) and the WRF-Chem outputs (several tens of GB).
Figures 2, 8, 10, 11, 12 and 13 can be remade from the repository alone.

## Data credits

Contains modified Copernicus Climate Change Service information (ERA5) and Copernicus Atmosphere Monitoring Service information (CAMS) [2026];
neither the European Commission nor ECMWF is responsible for any use of this information. SEVIRI images © EUMETSAT.
US Embassy PM2.5: US Department of State, AirNow programme; OpenAQ (openaq.org); official 2021 file: Yarber (2025), doi:10.5281/zenodo.16455539 (CC BY 4.0).
Airport reports: NOAA NCEI (ISD, GHCNh) and the Iowa Environmental Mesonet (Iowa State University). MODIS and CALIPSO: NASA.
The MIT licence covers the code and the tables made here, not the third-party data.

## Licence and citation

MIT licence. Please cite with the information in [`CITATION.cff`](CITATION.cff).
