# A dust emission scheme for Bodélé (Chad): right sources, wrong amount

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25277627.svg)](https://doi.org/10.5281/zenodo.25277627)

**Question.** Can a dust emission scheme built from satellite observations of the sources (instead of soil maps) fix the
misplaced sources of the AFWA scheme in WRF-Chem, and give the right amount of desert dust in N'Djamena PM2.5?

**Report:** [`report/report.md`](report/report.md). Follow-up to
[report v1.0.0](https://doi.org/10.5281/zenodo.25018307) on desert dust in N'Djamena PM2.5.

## The scheme

Dust flux = C × S × U³ (1 + Ut/U) (1 − Ut²/U²) when the 10 m wind U exceeds Ut and the soil is dry, where

- **S** is a source map from dust onsets seen by SEVIRI (daytime, 2021–2025);
- **Ut** = 9.2 m/s is the ERA5 wind threshold at the onsets (9.9 m/s for the WRF wind);
- **C** comes from a MODIS mass budget of the dust leaving the Bodélé area.

There is no clay, roughness or vegetation dependence.

## Main results

- **Where:** the sources are well placed (Bodélé first, Djourab weak), better than with the AFWA and GOCART source maps,
  against both SEVIRI and MODIS.
- **When:** the timing follows the observations, including in a season never seen before (2025-26).
- **How much:** failure. In WRF-Chem 4.7.1, the dust is about ten times too low. Even with CAMS dust at the domain boundaries,
  the observed desert share is not reached in March 2021. About half of the dust reaching N'Djamena arrives with air from the east,
  a region missing from the map.
- **Correction of report v1.0.0:** desert dust makes up **43 to 70 %** of dry-season PM2.5, not 39 to 67 %.
  Section 10 of the report lists all the corrections.

## Contents

| Folder | Content |
|---|---|
| `report/` | the report (English) and its 16 figures |
| `scripts/` | Python and shell scripts (comments in French); the report says which script makes each figure |
| `synthese/` | tables and results used in the text (CSV, TXT, NumPy), including the source maps (`carte_sources_1deg_*.npy`) |
| `runs_bords/`, `runs_maison/` | small result tables of the WRF-Chem runs (boundary experiment, twin test) |
| `wrf/` | the change to WRF-Chem 4.7.1 (`our_scheme.patch`) and the namelists of the March 2021 runs |
| `PLAN_SUITE.md` | the dated working log (in French): the rules of each test were written there before the calculation |
| `donnees/`, `fenetres.csv` | US Embassy PM2.5 series, N'Djamena airport METAR reports, list of the ten two-week windows |

## Data not included

All the input data are public; they are not redistributed here because of their size:
SEVIRI Dust RGB images (EUMETSAT, EUMETView), ERA5 and CAMS EAC4 (Copernicus), MODIS aerosol optical depth (NASA GIBS),
CALIPSO Level 2 aerosol profiles V5-00 (NASA ASDC), airport reports (NOAA ISD and GHCNh, stations N'Djamena `CDI0000FTTJ`
and Faya-Largeau `CDI0000FTTY`). The download scripts are in `scripts/`. The WRF-Chem outputs (several tens of GB) are not deposited.

## Licence and citation

MIT licence. Please cite with the information in [`CITATION.cff`](CITATION.cff).
