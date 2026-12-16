# A dust emission scheme for Bodélé: right sources, wrong amount

*Mahamat Ali Ousmane — December 2026.*

*Follow-up to report v1.0.0 (https://doi.org/10.5281/zenodo.25018307). The rules of every test were written before the calculation.*

---

## Summary

We built our own dust emission scheme. The wind law is a standard one. The sources come from dust uplift seen by the SEVIRI satellite instrument,
and the amount comes from a mass budget made with the MODIS satellite instrument. We tested the scheme without a transport model, then against measurements
in N'Djamena, then inside the WRF-Chem model.

- **Where:** the sources are well placed (Bodélé first, Djourab weak), better than with the AFWA and GOCART schemes.
- **When:** the timing follows the observations, including in a season never seen before.
- **How much:** failure. In WRF-Chem, the dust is about ten times too low. Even with CAMS dust at the domain boundaries,
  the observed desert share is not reached in March 2021. About half of the dust reaching N'Djamena comes from the east,
  a region missing from our map.

This work also corrects an error in report v1.0.0: desert dust makes up **43 to 70 %** of PM2.5 in the dry season, not 39 to 67 % (Section 3). The other corrections to report v1.0.0 are listed in Section 10.

## 1. Background

N'Djamena has one of the highest PM2.5 levels in the world: about 130 µg/m³ on average in the dry season. A large part comes from desert dust,
mainly from the Bodélé Depression, about 600 km to the north-east; on its own, it is thought to supply about half of the dust that reaches the Amazon each year (Koren et al., 2006).
The Harmattan wind lifts it and carries it to the city (Figure 1). The only published evaluation of WRF-Chem against the N'Djamena measurement finds, on the contrary, too much dust
in the dry season (mean bias +86 µg/m³ in 2021; Yarber and Jenkins, 2026).

Report v1.0.0 showed that the AFWA emission scheme of WRF-Chem (LeGrand et al., 2019) puts the sources in the wrong place. With the clay map shipped with WRF, the Djourab, a nearby sand sea,
emits more than Bodélé, which the satellites contradict. Instead of fixing AFWA, we built an emission scheme from observations of the sources themselves.

![Location](figures/fig01_situation.png)
**Figure 1.** a) N'Djamena, Bodélé and the model domains. b) Mean monthly PM2.5 at the US Embassy (2020–2025).

## 2. Data

| Dataset | What it measures | Use here |
|---|---|---|
| SEVIRI (Meteosat, "Dust RGB" image; Lensky and Rosenfeld, 2008), EUMETView images | dust seen from above, every 15 min | find where and when dust is lifted |
| ERA5 (Hersbach et al., 2020) | wind and soil moisture (reanalysis) | strength of uplift; air trajectories |
| MODIS Terra and Aqua: merged Dark Target / Deep Blue AOD, Collection 6.1 (MOD04_L2, MYD04_L2; Levy et al., 2013; Hsu et al., 2013), read from NASA GIBS images | aerosol optical depth (AOD): amount of aerosol in the column | calibration of the amount; checks |
| US Embassy PM2.5 (BAM-1020, AirNow programme; OpenAQ series completed with the AirNow archive) | fine particles at ground level, hourly (2020–2025) | the reference measurement in N'Djamena |
| Airport reports (METAR, SYNOP; ISD, Smith et al., 2011; GHCNh, Menne et al., 2024) | visibility, present weather (dust, haze…) | dust days; 2025-26 season |
| CAMS EAC4 (Inness et al., 2019) | Copernicus aerosol reanalysis | dust at the domain boundaries; composition |
| CALIPSO (CALIOP lidar, Level 2 aerosol profiles, version 5.00; Winker et al., 2009) | space lidar: vertical profile of dust | height of the dust |

## 3. Correction of report v1.0.0

**What we measure.** The Embassy PM2.5 mixes desert dust and local pollution (combustion, city dust).
To separate them without a model, we compare dust days with "clear" days, without dust or haze, which give the level of local pollution.
- The **lower bound** counts as desert dust only the excess on dust days.
- The **upper bound** counts as desert dust everything above a local floor.

**The error.** To recognise clear days, the program read the airport reports. When two reports had the same time,
it kept the SYNOP, which often codes "10 km" by default, instead of the METAR, which gives the real visibility (6 to 8 km). Hazy days were therefore classed as "clear",
and the level of local pollution came from the wrong days.

**The correction.** We read the visibility from the METAR reports only. The visibility threshold for a clear day (6 km) is chosen without looking at PM2.5: it is the highest one that leaves
at least three clear days in every month.

| | Dry season | November | February |
|---|---|---|---|
| v1.0.0 (error) | 39–67 % | 7–40 % | 53–76 % |
| **Corrected** | **43–70 %** | 22–58 % | 53–76 % |
| Other reasonable variants | 39–74 % | | |

The message of report v1.0.0 holds: desert dust makes up about half to two thirds of PM2.5. But the numbers change, especially in November.

![Corrected range](figures/fig02_observed_range.png)
**Figure 2.** a) Observed desert share, season and months: v1.0.0 (grey) and corrected versions. b) The same ranges for the three simulated windows (Section 8).

## 4. The scheme

**The formula.** Dust flux = C × S × U³ (1 + Ut/U) (1 − Ut²/U²), if the wind U exceeds the threshold Ut and the soil is dry (top-layer soil moisture ≤ 0.10 m³/m³).
- U³: lifted dust grows very fast with wind speed. This is the form of Marticorena and Bergametti (1995), written for the friction velocity;
  we apply it to the 10 m wind, and C absorbs the difference;
- Ut: below this threshold, nothing is lifted;
- S: the source map, which says where the ground can emit;
- C: the constant that sets the amount.

No clay, no roughness, no vegetation: the map S carries all the information about the ground.

**The map S: uplift seen by SEVIRI.** A "dust onset" is dust that appears on an image where there was none
within about 55 km one hour earlier. The idea comes from Schepanski et al. (2007, 2009), who trace plumes back to their starting point on images
taken every 15 minutes; here, the detection is automatic. We count these onsets, cell by cell, over ten two-week windows.
All the tests in this report use **map A**, built from five windows (F4, F5, F6, F8 and F10) and frozen before the tests. A map B, made from
the five other windows (F1, F2, F3, F7 and F9), was used to check its stability. The final map AB, from all ten windows, is the one in Figure 4.

The onsets fall where and when they are expected (Figure 3): at Bodélé and on its south-western edge; 85 to 93 % between 06 and 11 UTC, peaking at 09 UTC,
when the nocturnal low-level jet breaks down and its wind is mixed down to the surface (Washington and Todd, 2005; Schepanski et al., 2009); and with strong wind
(ERA5 median 9.4 m/s). **Night is excluded**: the desert ground cools and takes the colour of dust on the image, which creates false onsets with no wind.
In the dry season, night accounts for only about 8 % of the computed emission anyway.

![Dust onsets](figures/fig03_dust_onsets.png)
**Figure 3.** SEVIRI dust onsets: where (map), at what time, and with what ERA5 wind. The ten two-week windows are numbered F1 to F10,
from January 2021 to March 2025, two per dry season (one clean, one dusty). The panels use the four dusty windows F4, F6, F8 and F10;
the blue circles on the map are the onsets of F5, the clean window from 9 to 22 December 2022.

The maximum of the map lies on the south-western edge of Bodélé; the Djourab is about 80 times weaker (Figure 4). The wind threshold is 9.2 m/s.

![Source map](figures/fig04_source_map.png)
**Figure 4.** Source map (frequency of daytime onsets) and wind thresholds.

**The amount C: a mass budget.** With MODIS, we measure the dust around Bodélé; with ERA5 winds, we compute how much leaves the area through its four sides.
This outflow follows the predicted emission well (r = +0.80, Figure 5), and the ratio gives C = 2.74 × 10⁻¹¹.
The strongest day gives 0.76 Tg of dust, of the same order as the BoDEx field campaign (1.18 ± 0.45 Tg/day during a strong event; Todd et al., 2007).
*Warning sign:* the same calculation with CAMS gives a C 18.7 times smaller, because CAMS has almost no Bodélé plume.

![Calibration of C](figures/fig05_calibration_C.png)
**Figure 5.** Calibration of C: dust outflow from Bodélé (MODIS + wind) against predicted emission; check with CAMS; resulting daily emission.
F1 to F10: the ten two-week windows, from January 2021 to March 2025. The check with CAMS uses F1, F2, F3 and F5; F5 is the clean window
from 9 to 22 December 2022.

## 5. Emission only, without a transport model

We compute the emission with the same wind and the same law; only the source map changes, between ours, AFWA's and GOCART's (Ginoux et al., 2001). The tests
use windows that were not used to build the map. To compare, we use the **Spearman coefficient**: it is +1 if two series rise and fall
exactly together, and 0 if there is no link.

| | Our map | AFWA | GOCART |
|---|---|---|---|
| Emission: Bodélé / Djourab | 83 % / 2 % | 17 % / 67 % | 57 % / 32 % |
| Agreement with SEVIRI (where) | **+0.36** | +0.13 | +0.20 |
| Agreement with MODIS (where) | **+0.21** | −0.28 | −0.17 |
| Agreement with MODIS (when) | +0.62 | +0.62 | +0.61 |

**Reading.** The three maps give the same timing, because it comes from the wind. Our map is the only one that puts the dust where both satellites see it
(Figure 6). AFWA puts most of it in the Djourab.

![Emission only](figures/fig06_emission_only.png)
**Figure 6.** Top: emission predicted by the three maps and dust frequency observed by SEVIRI. Bottom: timing against MODIS, and prediction of dust days at Faya.

**A check with another satellite.** We also built a map from MODIS alone (frequency of AOD ≥ 0.5), which does not use SEVIRI.
By the rule set in advance, it confirms our map only in part: weak Djourab, yes; Bodélé first, no (agreement +0.37, threshold 0.4).
Yet our three strongest cells are also among the strongest in MODIS (Figure 7). The disagreement comes mainly from the south-west, where MODIS also sees
smoke from fires, and from west of Bodélé (Termit, Agadem), where MODIS sees a lot of dust and SEVIRI no uplift: plume transport, or missed sources?
The question remains open.

![MODIS map](figures/fig07_modis_map.png)
**Figure 7.** Our map, the MODIS map, the map of Parajuli and Zender (2017), and their cell-by-cell comparison.

## 6. Link with N'Djamena

**Question.** When Bodélé emits, does the dust observed in N'Djamena rise the next day? We answer without a full transport model, using the computed emission
of the day before (E1) and air trajectories (I2).

**Days never seen (five seasons, outside the windows used to build the map).** The link exists: on the days when Bodélé emitted most, the observed dust is much higher
(Figure 8, middle). But it is moderate: Spearman +0.36, below the threshold of 0.4 set in advance, once the correction of Section 3 is applied (+0.41 before).
The two other rules pass, narrowly.

![Link with N'Djamena](figures/fig08_link_test_days.png)
**Figure 8.** Test days: one season as an example, observed dust by the emission of the day before, and the rules set in advance.

**An entirely new season (2025-26).** The scheme was frozen, and the rules written, before seeing these data. Embassy PM2.5 no longer exists (stopped in March 2025):
we therefore judge with the airport visibility. The link holds (+0.31, threshold 0.25): the largest drops in visibility follow the emission peaks of the day before (Figure 9).

![2025-26 season](figures/fig09_season_2025_26.png)
**Figure 9.** 2025-26 season: Bodélé emission of the day before and visibility in N'Djamena; rules compared with the known seasons.

**November.** There is no link: according to CAMS, half of the November "dust" days are actually bushfire smoke.

**Where does the air come from?** For each day, we follow the air backwards for 72 hours from N'Djamena (Figure 10). At 925 hPa, about 1 km above ground:
- 49 % of the observed dust arrives with air that passed over Bodélé;
- 48 % arrives with air from the east (Ennedi, eastern Chad, Sudan), and these are the dustiest days.

At 850 hPa (about 1.5 km), the east dominates (66 %). Our map, built mainly around Bodélé, hardly covers this eastern half.

![Origin of the air](figures/fig10_air_origin.png)
**Figure 10.** Share of air and share of observed dust by origin of the air, at two heights.

## 7. Inside WRF-Chem

**Set-up.** WRF-Chem 4.7.1 (Grell et al., 2005; Skamarock et al., 2019), same configuration as in report v1.0.0 (ERA5, 27 and 9 km grids); only the emission routine changes. For the WRF wind, the threshold is 9.9 m/s (same quantile as 9.2 m/s for ERA5, set on window F5). We checked that the model
computes exactly our formula, to within 0.00 %. Three two-week windows: F1 (January 2021, clean season), F2 (March 2021, dust season),
F3 (December 2021, clean season). None was used to build the map.

**The desert-share test** compares the simulated desert share in N'Djamena with the observed range of Section 3. It passes if the two ranges overlap.

| | F1 | F2 | F3 |
|---|---|---|---|
| Desert share: our scheme | 1 % | 2 % | 4 % |
| Desert share: observed | 34–66 % | 54–78 % | 38–58 % |
| Desert share: AFWA | 46 % | 48 % | 94 % |
| Daily correlation with the measurement | 0.04 | **0.83** | **0.82** |

![Our scheme against AFWA](figures/fig11_wrfchem_desert_share.png)
**Figure 11.** Desert share in N'Djamena: observed (grey), AFWA, our scheme, and our scheme with C corrected window by window.

**Reading.** By the rules, our scheme is **worse than AFWA** for the amount. But it puts the dust days at the right time (correlation 0.83 in March 2021),
and it puts no dust on the clean days where AFWA did.

**Why too little? The "twin" test.** We applied the calibration method of Section 4 to the output of the model itself, whose true emission is known.
The method underestimates the emission by a factor of 7 to 14 depending on the window. Explanation: much of the emitted dust falls back inside the source area
(especially the large grains) before leaving it. The budget only sees what leaves. Because this factor changes from one window to another, a single correction of C cannot be fixed.

**What is not the cause.**
- The time of emission: 07–13 h in the model, like the SEVIRI onsets.
- Deposition: at night, the dust of the Bodélé area is not destroyed; 72 to 93 % of it leaves to the west and south, and only about 10 % is deposited (Figure 12).

The problem is that nothing replaces this dust: the air arriving from the north-east is almost clean in the model, while the CALIPSO lidar sees dust in it (Figure 13).
In the dust season, the model dust is also too low in the atmosphere: mean height 0.56–0.70 km, against 0.84–1.20 km for CALIPSO.

![Fate of the dust at night](figures/fig12_night_fate.png)
**Figure 12.** Fate of the dust of the Bodélé area in the model, by day and by night: outflow, deposition, remainder.

![CALIPSO](figures/fig13_calipso_profiles.png)
**Figure 13.** Vertical dust profiles: CALIPSO lidar (black), our scheme (orange) and CAMS (purple), over Bodélé and to the south, by day and by night.

## 8. Dust from the boundaries

**Idea.** In our simulations, no dust enters through the domain boundaries. We ran a simulation **with no emission**, with CAMS dust
at the boundaries, then added it to our scheme with C × 9.8. Because the dust does not act on the model's weather (checked: identical weather, bit for bit),
the two simulations can be added.

| | F1 | F2 | F3 |
|---|---|---|---|
| Boundaries only | 7 % | 10 % | 5 % |
| Boundaries + C × 9.8 | 17 % | 31 % | 41 % |
| Observed | 34–66 % | 54–78 % | 38–58 % |
| Desert-share test | failed* | **failed** | passed* |

\* F1 passes if present weather is read from the METAR reports only (the lower bound drops to 20 %). F3 passes with a factor computed partly on F3 itself.

**Verdict: not established.** What is certain:
- F2, the only dust-season window, fails clearly;
- the dust column remains 3 to 5 times weaker than MODIS;
- the boundaries add only 4 to 14 points of desert share.

In Figure 14, the model puts the dust on the right days, but in far too small amounts; the 24 March episode is almost entirely missing.

![Boundaries, March 2021](figures/fig14_boundaries_F2.png)
**Figure 14.** March 2021: a) desert dust day by day, observed and simulated; b) desert-share test; c) column against MODIS.
(Same figures for F1 and F3: `figures/fig14b_boundaries_F1.png`, `figures/fig14c_boundaries_F3.png`.)

## 9. Limitations and next steps

1. **Eastern sources:** about half of the observed dust arrives with air from the east. The map must be extended (SEVIRI covers the region) and the domain enlarged.
2. **Amount:** C must be calibrated differently, by a direct model–satellite comparison over the source, and the wind law must be revisited for storms.
   With C corrected, the strongest day would give 5 to 11 Tg, against 1.18 ± 0.45 Tg/day measured during BoDEx (Todd et al., 2007).
3. **Night:** night-time uplift (dust storms from convection, mainly in summer) is ignored.
4. **Observations:** a single PM station, stopped in March 2025. Dust lifted by the wind inside the city counts as desert dust. Example: the episode of
   7–10 January 2021, strong in N'Djamena while Bodélé was calm.

## 10. Corrections to report v1.0.0

This work revealed errors in the published report v1.0.0. They will be carried over to a corrected version of that report.

| In report v1.0.0 | Correction | Reason |
|---|---|---|
| Observed desert share: 39–67 % in the dry season | 43–70 % | clear days wrongly chosen (SYNOP instead of METAR), Section 3 |
| March 2021, recalibrated AFWA: 60 % (47–81 %) | 86 % (68–116 %) | recalibration done with wrong optics (model AODs too high ×1.45) |
| "Optics ruled out by a test" | wrong sentence: the optics were at fault | same optics error |
| Column over N'Djamena: ×2 to ×4 relative to MODIS in the clean season | ×1.3 to ×2.1 | same optics error |
| Dust entering through the boundaries: estimated | measured with a simulation (Section 8) | "boundaries only" experiment |
| "MODIS Deep Blue" product | merged Dark Target / Deep Blue AOD, Collection 6.1 | NASA metadata of the layer read; data and calculations unchanged |

## Code and data availability

- **Model.** WRF-Chem 4.7.1 (Grell et al., 2005; Skamarock et al., 2019). A single routine is modified: `source_dust`, in `chem/module_gocart_dust_afwa.F`
  (option `dust_opt = 3`), which computes our formula instead of the AFWA one. The map S is written into the EROD field of the input files (`wrfinput`),
  and C is passed through the `dust_alpha` namelist parameter.
- **Analyses.** Python scripts in the `scripts/` folder. Each figure comes from a single script:
  Figure 1 `figure_situation.py`; 2 `figure_fourchette_v2_en.py`; 3 `debuts_soulevement_saisons.py`; 4 `carte_sources_seuils.py`; 5 `calage_amplitude.py`;
  6 `schema_hors_ligne_fig.py`; 7 `carte_modis_independante.py`; 8, 10 and 11 `figures_rapport_v2_en.py`; 9 `figure_lien_2025_26_en.py` (values from `lien_2025_26.py`);
  12 `figure_bilan_nuit_en.py`; 13 `figure_verif_calipso_en.py`; 14 `figure_bords_v2_en.py`.
- **Test rules.** Written and dated before each calculation in the log `PLAN_SUITE.md` (in French).
- **Data.** All public (Section 2 and references).

## Appendix — Decisions made after the fact

The rules of every test were written before the calculation. Five decisions were made after seeing results; they change what is presented.

| Date | Decision | Why | Effect |
|---|---|---|---|
| 10/12/2026 | Night excluded from the source map (author's decision) | false signals from cold ground on the images; the dawn confirmation rule let false onsets through | daytime map only |
| 10/12/2026 | Final map AB (ten windows) built despite the failure of the map stability test | author's choice; Djourab 3 % (map A) against 21 % (map B) | the tests use map A, frozen before |
| 13/12/2026 | Kok optics adopted (size distribution of Kok, 2011, within each bin) | after the failure of the optics check (AOD computed by the model from CAMS dust, compared with the CAMS AOD); method written before the calculation | all model AODs ÷1.45 |
| 15/12/2026 | Observed range rebuilt (Section 3) | SYNOP/METAR reading error | 39–67 → 43–70 % |
| 15/12/2026 | Variant "present weather from METAR only" | added after the main calculation | changes the F1 verdict (Section 8) |

## References

- Ginoux, P., Chin, M., Tegen, I., Prospero, J. M., Holben, B., Dubovik, O., and Lin, S.-J. (2001). Sources and distributions of dust aerosols simulated with the GOCART model. *J. Geophys. Res.*, 106(D17), 20255–20273. https://doi.org/10.1029/2000JD000053
- Kok, J. F. (2011). A scaling theory for the size distribution of emitted dust aerosols suggests climate models underestimate the size of the global dust cycle. *PNAS*, 108(3), 1016–1021. https://doi.org/10.1073/pnas.1014798108
- Koren, I., Kaufman, Y. J., Washington, R., Todd, M. C., Rudich, Y., Martins, J. V., and Rosenfeld, D. (2006). The Bodélé depression: a single spot in the Sahara that provides most of the mineral dust to the Amazon forest. *Environ. Res. Lett.*, 1, 014005. https://doi.org/10.1088/1748-9326/1/1/014005
- LeGrand, S. L., Polashenski, C., Letcher, T. W., Creighton, G. A., Peckham, S. E., and Cetola, J. D. (2019). The AFWA dust emission scheme for the GOCART aerosol model in WRF-Chem v3.8.1. *Geosci. Model Dev.*, 12, 131–166. https://doi.org/10.5194/gmd-12-131-2019
- Marticorena, B., and Bergametti, G. (1995). Modeling the atmospheric dust cycle: 1. Design of a soil-derived dust emission scheme. *J. Geophys. Res.*, 100(D8), 16415–16430. https://doi.org/10.1029/95JD00690
- Parajuli, S. P., and Zender, C. S. (2017). Connecting geomorphology to dust emission through high-resolution mapping of global land cover and sediment supply. *Aeolian Res.*, 27, 47–65. https://doi.org/10.1016/j.aeolia.2017.06.002
- Schepanski, K., Tegen, I., Laurent, B., Heinold, B., and Macke, A. (2007). A new Saharan dust source activation frequency map derived from MSG-SEVIRI IR-channels. *Geophys. Res. Lett.*, 34, L18803. https://doi.org/10.1029/2007GL030168
- Schepanski, K., Tegen, I., Todd, M. C., Heinold, B., Bönisch, G., Laurent, B., and Macke, A. (2009). Meteorological processes forcing Saharan dust emission inferred from MSG-SEVIRI observations of subdaily dust source activation and numerical models. *J. Geophys. Res.*, 114, D10201. https://doi.org/10.1029/2008JD010325
- Todd, M. C., Washington, R., Martins, J. V., Dubovik, O., Lizcano, G., M'Bainayel, S., and Engelstaedter, S. (2007). Mineral dust emission from the Bodélé Depression, northern Chad, during BoDEx 2005. *J. Geophys. Res.*, 112(D6). https://doi.org/10.1029/2006JD007170
- Washington, R., and Todd, M. C. (2005). Atmospheric controls on mineral dust emission from the Bodélé Depression, Chad: the role of the low level jet. *Geophys. Res. Lett.*, 32(17). https://doi.org/10.1029/2005GL023597
- Yarber, A. Y., and Jenkins, G. S. (2026). An evaluation of WRF-Chem's performance in simulating PM2.5 in West African cities. *J. Geophys. Res. Atmos.*, 131(7), e2025JD045007. https://doi.org/10.1029/2025JD045007

**Data and models**

- Grell, G. A., Peckham, S. E., Schmitz, R., McKeen, S. A., Frost, G., Skamarock, W. C., and Eder, B. (2005). Fully coupled "online" chemistry within the WRF model. *Atmos. Environ.*, 39(37), 6957–6975. https://doi.org/10.1016/j.atmosenv.2005.04.027
- Hersbach, H. et al. (2020). The ERA5 global reanalysis. *Q. J. R. Meteorol. Soc.*, 146(730), 1999–2049. https://doi.org/10.1002/qj.3803
- Hsu, N. C., Jeong, M.-J., Bettenhausen, C., Sayer, A. M., Hansell, R., Seftor, C. S., Huang, J., and Tsay, S.-C. (2013). Enhanced Deep Blue aerosol retrieval algorithm: The second generation. *J. Geophys. Res. Atmos.*, 118(16), 9296–9315. https://doi.org/10.1002/jgrd.50712
- Inness, A. et al. (2019). The CAMS reanalysis of atmospheric composition. *Atmos. Chem. Phys.*, 19(6), 3515–3556. https://doi.org/10.5194/acp-19-3515-2019
- Lensky, I. M., and Rosenfeld, D. (2008). Clouds-Aerosols-Precipitation Satellite Analysis Tool (CAPSAT). *Atmos. Chem. Phys.*, 8(22), 6739–6753. https://doi.org/10.5194/acp-8-6739-2008
- Levy, R. C., Mattoo, S., Munchak, L. A., Remer, L. A., Sayer, A. M., Patadia, F., and Hsu, N. C. (2013). The Collection 6 MODIS aerosol products over land and ocean. *Atmos. Meas. Tech.*, 6(11), 2989–3034. https://doi.org/10.5194/amt-6-2989-2013
- Menne, M. J. et al. (2024). Global Historical Climatology Network-hourly (GHCNh), Version 1 [dataset]. NOAA National Centers for Environmental Information. https://doi.org/10.25921/jp3d-3v19
- MODIS Atmosphere Science Team (2017). MODIS/Terra and MODIS/Aqua Aerosol 5-Min L2 Swath 10km, Collection 6.1 [dataset]. NASA LAADS DAAC. https://doi.org/10.5067/MODIS/MOD04_L2.061; https://doi.org/10.5067/MODIS/MYD04_L2.061
- NASA Langley ASDC. CALIPSO Lidar Level 2 Aerosol Profile, V5-00 [dataset]. https://doi.org/10.5067/CALIOP/CALIPSO/CAL_LID_L2_05kmAPro-Standard-V5-00
- Skamarock, W. C., Klemp, J. B., Dudhia, J., Gill, D. O., Liu, Z., Berner, J., Wang, W., Powers, J. G., Duda, M. G., Barker, D. M., and Huang, X.-Y. (2019). A Description of the Advanced Research WRF Model Version 4. NCAR. https://doi.org/10.5065/1dfh-6p97
- Smith, A., Lott, N., and Vose, R. (2011). The Integrated Surface Database: Recent developments and partnerships. *Bull. Amer. Meteor. Soc.*, 92(6), 704–708. https://doi.org/10.1175/2011BAMS3015.1
- Winker, D. M., Vaughan, M. A., Omar, A., Hu, Y., Powell, K. A., Liu, Z., Hunt, W. H., and Young, S. A. (2009). Overview of the CALIPSO mission and CALIOP data processing algorithms. *J. Atmos. Oceanic Technol.*, 26(11), 2310–2323. https://doi.org/10.1175/2009JTECHA1281.1
- Data without a DOI: US Embassy PM2.5 (AirNow programme, https://www.airnow.gov; OpenAQ, site 8553); SEVIRI Dust RGB images (EUMETSAT, EUMETView); MODIS images (NASA GIBS / Worldview).
