# A dust emission scheme for Bodélé: satellite-based sources, wrong amount

*Mahamat Ali Ousmane — December 2026. Version 2.0.0. It replaces versions 1.0.0 and 1.0.1; what changed is in Section 10.*

*Companion to the report on desert dust in N'Djamena PM2.5, version 2.0.0 (https://doi.org/10.5281/zenodo.25018306), called "the PM2.5 report" below. The rules of every test were written before the calculation, except the decisions listed in the Appendix.*

---

## Summary

We built our own dust emission scheme. The wind law is a standard one. The sources come from dust uplift seen by the SEVIRI satellite instrument,
and the amount comes from a mass budget made with the MODIS satellite instrument. We tested the scheme without a transport model, then against measurements
in N'Djamena, then inside the WRF-Chem model.

- **Where:** without a transport model, our sources (Bodélé first, the area north of Faya-Largeau weak) agree better with the satellites than those of the AFWA and GOCART schemes. The agreement is modest:
  +0.36 with SEVIRI, which also served to build the map, and +0.21 with MODIS (1 would be perfect). An independent map made from MODIS alone does not confirm our map by the rule set in advance (Section 5), and inside WRF-Chem the contrast between Bodélé and its surroundings is not closer to MODIS than with AFWA (Section 7).
- **When:** the timing of uplift follows the satellites (+0.62 with MODIS), and in WRF-Chem the dust days of N'Djamena come at the right time in the two windows with dust episodes
  (daily correlation 0.84 in March 2021 and 0.83 in December 2021). This is as good as with AFWA (0.88 and 0.85), not better: the timing comes from the wind.
  The link between Bodélé and N'Djamena is visible in the measurements, but whether it passes the rules set in advance depends on how the airport reports are read:
  +0.45, +0.37 or +0.30 for a threshold of 0.4. We call it **not established** (Section 6).
- **How much:** failure. In WRF-Chem, the dust is far too low: over the source, 10 to 15 times against the CALIPSO lidar by day and 16 to 47 times against MODIS, which counts all aerosols; in N'Djamena, 9 to 35 times in the two windows with dust episodes.
  Part of the reason is the mass budget: tested inside the model, where the true emission is known, it underestimates the emission 7 to 14 times. The satellite passes before most of the dust has left the source area, the method uses a wind that is too weak for the dust layer, and the assumed optics add a factor of about 1.7 (Section 7).
  This is not the whole reason: even with C multiplied by 9.8 (a trial value, Section 7) and CAMS dust at the domain boundaries, the observed desert share is not reached in March 2021, and the simulated dust is too low on all nine dust days.
- **From where:** we cannot say which share of the dust of N'Djamena comes from Bodélé. About 0.5 km above the ground, the air passes over the south-eastern side of the Bodélé area or just outside it:
  the share goes from 34 to 86 % when the arrival point or the edge of the area is moved by 0.5 to 1.5° (Section 6).

The observed desert share used here is that of the PM2.5 report, version 2.0.0: **35 to 71 %** of PM2.5 from November to March (Section 3).

## 1. Background

N'Djamena has one of the highest PM2.5 levels in the world: about 136 µg/m³ on average in the dry season (November–April). A large part comes from desert dust,
usually attributed mainly to the Bodélé Depression, about 600 km to the north-east (Section 6 tests this only in part); on its own, it is thought to supply about half of the dust that reaches the Amazon each year (Koren et al., 2006).
The Harmattan wind lifts it and carries it to the city (Figure 1). The only published evaluation of WRF-Chem against the N'Djamena measurement finds, on the contrary, too much dust
in the dry season (mean bias +86 µg/m³ in 2021; Yarber and Jenkins, 2026).

The PM2.5 report shows that the AFWA emission scheme of WRF-Chem (LeGrand et al., 2019) puts the sources in the wrong place. With the clay map shipped with WRF, an area north of Faya-Largeau (17.8–20° N, 17–21° E)
emits more than Bodélé, which the satellites contradict. That report also tested a corrected AFWA in March 2021 (clay removed from the emission efficiency, sources weighted with a SEVIRI map):
the simulated dust was within the observed range on none of the nine dust days. Here we try another way: an emission scheme built directly from observations of the sources.

![Location](figures/fig01_situation.png)
**Figure 1.** a) N'Djamena, Bodélé and the model domains. Dotted: the centre of the Bodélé Depression (16–17.8° N, 16.5–19° E) and the area north of Faya-Largeau. The "Bodélé area" of the calculations is larger: 15.5–18° N, 14.5–19.5° E. b) Mean monthly PM2.5 at the US Embassy (2020–2025; storm hours kept, Section 3).

## 2. Data

| Dataset | What it measures | Use here |
|---|---|---|
| SEVIRI (Meteosat, "Dust RGB" image; Lensky and Rosenfeld, 2008), EUMETView images | dust seen from above, every 15 min | find where and when dust is lifted |
| ERA5 (Hersbach et al., 2020) | wind and soil moisture (reanalysis) | strength of uplift; air trajectories |
| MODIS Terra and Aqua: merged Dark Target / Deep Blue AOD, Collection 6.1 (MOD04_L2, MYD04_L2; Levy et al., 2013; Hsu et al., 2013), read from NASA GIBS images | aerosol optical depth (AOD): amount of aerosol in the column | calibration of the amount; checks |
| US Embassy PM2.5 (BAM-1020, AirNow programme; AirNow archive completed with OpenAQ; official 2021 file, Yarber, 2025) | fine particles at ground level, hourly (2020–2025) | the reference measurement in N'Djamena |
| Airport reports (METAR, SYNOP; ISD, Smith et al., 2011; GHCNh, Menne et al., 2024; METAR archive of the Iowa Environmental Mesonet) | visibility, present weather (dust, haze…) | dust days; 2025-26 season; WRF wind check |
| CAMS EAC4 (Inness et al., 2019) | Copernicus aerosol reanalysis | dust at the domain boundaries; composition |
| CALIPSO (CALIOP lidar, Level 2 aerosol profiles, version 5.00; Winker et al., 2009) | space lidar: vertical profile of dust | height of the dust |

## 3. The observed desert share

The full method, its tests and its limits are in the PM2.5 report (Sections 2 and 4). In short:

**What we measure.** The Embassy PM2.5 mixes desert dust and local pollution (combustion, city dust). To separate them without a model, we use the reports of the airport.
- The **lower limit** counts as desert dust only the excess on **dust days**: days when dust, or a visibility of 5 km or less, is reported **between 09 and 16 UTC**.
  The excess is counted above the median of the other days within 15 days.
- The **upper limit** counts as desert dust everything above a local floor, taken from days that are clear from 06 to 18 UTC (no dust or haze, visibility of 6 km or more).

**Why midday only.** In the morning and in the evening, local pollution trapped near the ground also lowers the visibility and is often reported as dust or haze.
Of the 639 valid days (November–March, 2020-21 to 2024-25), 272 have dust at midday; on 195 others, dust is reported only in the morning or evening, and those days are closer to clear days than to dust days (mean PM2.5 of 100 µg/m³, against 74 on the 172 clear days and 198 on dust days).
Version 1.0.1 of this report counted them as dust days.

**Hours.** All times are UTC. The clock of the Embassy series was rebuilt for the PM2.5 report (its Section 2.1): in version 1.0.1, about half of the hours of the whole series were dated one hour too early or too late.
In our three windows only 28 to 31 March 2021 are concerned. The monitor cannot report more than 985 µg/m³. Flagged hours (ceiling, isolated peaks, values marked invalid in the official file)
are kept when an airport report within one hour gives a visibility of 5 km or less.

| | Nov–Mar | Nov | Dec | Jan | Feb | Mar |
|---|---|---|---|---|---|---|
| **This version** (639 days) | **35–71 %** | 7–58 % | 32–67 % | 36–74 % | 49–76 % | 34–71 % |
| Version 1.0.1 of this report | 46–71 % | 23–59 % | 41–66 % | 53–76 % | 55–76 % | 45–70 % |
| PM2.5 report, version 1.0.0 (error) | 39–67 % | 7–40 % | 36–64 % | 45–72 % | 53–76 % | 35–64 % |

If a single figure is needed: about half (53 %, ±18 points). This is the middle of the range, a convention and not a measurement (PM2.5 report, Section 4.5).
Other reasonable choices move the lower limit between 24 and 46 % and the upper limit between 66 and 75 % (83 % if clear days need a visibility of 8 km, but only 11 such days remain in five winters). The definition of a dust day was adopted after an audit had shown the problem,
not fixed in advance. In the three windows that we simulated, the observed share is **4–63 %** (F1), **59–84 %** (F2) and **31–58 %** (F3).
F1 has a single dust day in 13, so its range is very wide and tests almost nothing (Section 8).

![Observed range](figures/fig02_observed_range.png)
**Figure 2.** a) Observed desert share, whole season and months: this version (orange) and the earlier ones (grey). b) The three simulated windows, with the boundary experiment of Section 8;
for the model, the dot is the central value and the bar covers the definition of PM2.5.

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
All the tests in this report use **map A**, built from five windows (F4, F5, F6, F8 and F10, 2022–2025) and frozen before the tests. A map B, made from
the five other windows (F1, F2, F3, F7 and F9), was used to check its stability. Four of the five rules set in advance are met: the two maps agree (+0.61), have the same maximum, their strongest cells are neighbours, and they give the same wind threshold.
**One rule fails:** the area north of Faya-Largeau reaches 21 % of Bodélé on map B, against 3 % on map A (at most 10 % was allowed on both). This area is weaker than Bodélé on both maps, but how much weaker is not well known.
The final map AB, from all ten windows, is the one in Figure 4; we built it despite this failure (Appendix).

The onsets fall where and when they are expected (Figure 3): the densest are at Bodélé and on its south-western edge (many others lie farther west,
in Niger, Mali and southern Algeria, far from Bodélé); 80 to 93 % between 06 and 11 UTC in the four dusty windows (67 % in the clean window F5), peaking at 09 UTC,
when the nocturnal low-level jet breaks down and its wind is mixed down to the surface (Washington and Todd, 2005; Schepanski et al., 2009); and with strong wind
(ERA5 median 9.4 m/s). **Night is excluded**: the desert ground cools and takes the colour of dust on the image, which creates false onsets with no wind.
In the dry season, night accounts for only about 8 % of the computed emission anyway.

![Dust onsets](figures/fig03_dust_onsets.png)
**Figure 3.** SEVIRI dust onsets: where (map), at what time, and with what ERA5 wind. The ten two-week windows are numbered F1 to F10,
from January 2021 to March 2025, two per dry season (one clean, one dusty). The panels use the four dusty windows F4, F6, F8 and F10;
the blue circles on the map are the onsets of F5, the clean window from 9 to 22 December 2022.

The maximum of the map lies on the south-western edge of Bodélé. On map A, used by all the tests, the area north of Faya-Largeau is about 100 times weaker than the maximum;
on the final map AB (Figure 4), about 30 times. The scheme uses the wind threshold of map A, 9.2 m/s (6 to 9 m/s was expected in advance); the thresholds drawn in Figure 4 are those of map AB
(9.0 m/s for all source cells, 9.3 m/s for Bodélé, 10.1 m/s on its south-western edge).

![Source map](figures/fig04_source_map.png)
**Figure 4.** Final source map AB (frequency of daytime onsets, ten windows) and its wind thresholds.

**The amount C: a mass budget.** With MODIS, we measure the dust around Bodélé; with ERA5 winds, we compute how much leaves the area through its four sides.
This outflow follows the predicted emission well (r = +0.80, Figure 5), and the ratio gives C = 2.74 × 10⁻¹¹ (value frozen before the tests;
2.75 × 10⁻¹¹ after a later data fix). Its statistical uncertainty is about −10 to +20 % (90 % interval, bootstrap on days); another estimator (median of the daily ratios) gives a C twice as large.
Window by window, C is much less stable: from 0.7 to 5.3 × 10⁻¹¹, with only 2 to 10 passes in each window, and the three largest passes carry half of the weight of the fit.
The bias of the method found in Section 7 is larger still (a factor of 7 to 14).
The strongest day gives 0.76 Tg of dust, of the same order as the BoDEx field campaign (1.18 ± 0.45 Tg/day during a strong event; Todd et al., 2007).
*Warning sign:* the same calculation with CAMS gives a C about 19 times smaller (1.5 to 2 times was expected in advance), because CAMS has almost no Bodélé plume.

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
| Emission: Bodélé / north of Faya ¹ | 83 % / 2 % | 17 % / 67 % | 57 % / 32 % |
| Agreement with SEVIRI (where) ² | **+0.36** | +0.13 | +0.20 |
| Agreement with MODIS (where) ³ | **+0.21** | −0.28 | −0.17 |
| Agreement with MODIS (when) | +0.62 | +0.62 | +0.61 |

¹ All ten windows. Boxes: 15.5–18° N, 14.5–19.5° E and 17.8–20° N, 17–21° E. They share one row of ERA5 points at 18° N; without this double count, AFWA puts 10 % (not 17 %) at Bodélé, GOCART 50 % and our map 82 %.
² Same instrument and same colour thresholds as our map: not an independent check.
³ Check added after the SEVIRI test (Appendix).

**Reading.** The three maps give the same timing, because it comes from the wind. Of the three, our map agrees best with both satellites, but the agreement is modest
(Figure 6). AFWA puts most of it north of Faya-Largeau. One result is against our map: at Faya-Largeau itself, the dust days are predicted a little less well with our emission (area under the ROC curve 0.85)
than with AFWA, GOCART or the wind alone (0.89).

![Emission only](figures/fig06_emission_only.png)
**Figure 6.** Top: emission predicted by the three maps and dust frequency observed by SEVIRI. Bottom: timing against MODIS, and prediction of dust days at Faya.

**A check with another satellite.** We also built a map from MODIS alone (frequency of AOD ≥ 0.5), which does not use SEVIRI.
By the rule set in advance, MODIS does **not** confirm our map: the rank correlation between our map and the MODIS map is +0.37 (threshold 0.4), and the Bodélé cells are not all among the
10 % strongest in MODIS. Only the weakness of the area north of Faya-Largeau is confirmed. Read after the fact, our three strongest cells are among the five strongest in MODIS (Figure 7). The disagreement comes mainly from the south-west, where MODIS also sees
smoke from fires, and from west of Bodélé (Termit, Agadem), where MODIS sees a lot of dust and SEVIRI no uplift: plume transport, or missed sources?
The question remains open.

![MODIS map](figures/fig07_modis_map.png)
**Figure 7.** Our map, the MODIS map, the map of Parajuli and Zender (2017), and their cell-by-cell comparison.

## 6. Link with N'Djamena

**Question.** When Bodélé emits, does the dust observed in N'Djamena rise the next day? We answer without a full transport model, using the computed emission
of the day before (E1) and air trajectories (I2). "Observed dust" is the lower limit of Section 3, in µg/m³; it is zero on days without dust at midday.

**Days never seen (five seasons, outside the ten windows; 467 days).** The link is visible. Dust is seen in N'Djamena on 73 % of the days that follow the strongest fifth of the emission,
against 16 % after the weakest fifth (Figure 8b). But the answer to the rules set in advance depends on how the airport reports are read:

| Rule set in advance | Threshold | Dust seen at midday (this version) | Same, METAR reports only | Dust seen at any time, 06–18 UTC |
|---|---|---|---|---|
| Emission of the day before (E1) | > 0.4 | **+0.45** | +0.30 | +0.37 |
| Same, for equal wind along the path | > 0.3 | **+0.40** | +0.25 | **+0.34** |
| Trajectory index (I2) | > 0.3 | **+0.43** | **+0.32** | **+0.32** |

*Rank (Spearman) correlations; bold: rule met. The days without observed dust (308, 391 and 182 of the 467 days) limit the highest value that E1 could reach: 0.85, 0.65 and 0.98. The threshold of 0.4 is therefore not equally strict in the three columns.*

With the definition used in this version, the three rules are met. This definition was chosen for the PM2.5 report, without looking at this link, but it was chosen after the rules.
With the two other readings, one or two of the three rules fail. **We therefore do not claim that the link is established.** The first value (+0.45) has a 95 % interval of +0.31 to +0.57 when whole months are drawn at random.
Version 1.0.1 gave +0.37 and reported a failure.

![Link with N'Djamena](figures/fig08_link_test_days.png)
**Figure 8.** Test days. a) One season: computed emission of the day before and observed dust. b) Share of days with dust in N'Djamena, by fifth of the emission of the day before. c) The three rules, for three readings of the airport reports.

**An entirely new season (2025-26).** The scheme was frozen, and the rules written, before seeing these data. Embassy PM2.5 no longer exists (stopped in March 2025):
we therefore judge with the airport visibility, from December to March (116 days). The result is consistent with the rule (+0.31, threshold 0.25): the largest drops in visibility follow
the emission peaks of the day before (Figure 9). But it is a narrow pass: the 95 % interval is +0.05 to +0.54 (whole weeks drawn at random), and among the known seasons 2024-25 stays below all the thresholds (+0.15, +0.13 and +0.08). As written before the test, a narrow pass proves nothing.
November was left out in advance, because half of its dust days were then thought to be smoke; version 2.0.0 no longer supports this reason (Section 10). Three other reservations, also listed in the Appendix:
- in 2025-26, the daytime visibility comes mostly from SYNOP reports (90 % of the hours from November to March), not from METAR reports as the rule required;
  on the known seasons, SYNOP visibility gives a link stronger by 0.03 to 0.16 than METAR visibility, comparable to or larger than the margin above the threshold (0.06);
- a check of the ERA5 data written before the test failed as written (wind and soil moisture outside the range of the five known seasons);
  the test was continued after verifying that the data were not corrupted;
- a second check written before the test (GHCNh against ISD, daily minimum visibility) was only done afterwards. It passes when both archives are read in the same way
  (correlation 0.97, same class on 99 % of days) and fails against the METAR reports alone (0.68 and 79 %; limits 0.9 and 90 %).

We also read this season again with the midday reports only (09–16 UTC), as in Section 3. This check was added afterwards. 2025-26 played no part in the choice of the midday definition, but we already knew that the whole-day indicator was saturated in that season.
The link is then clearer: +0.45 (interval +0.19 to +0.66), +0.39 and +0.39 for the three rules (thresholds 0.25, 0.20 and 0.20). Dust is seen at midday on 77 % of the days that follow the strongest third of the emission,
against 28 % after the weakest third. With the reports of the whole day, 90 % of the days count as dust days, and the difference disappears.
Most of these dust days come from the weather codes of the SYNOP reports: with a visibility of 5 km or less alone, the shares at midday are 31 % and 5 %.

![2025-26 season](figures/fig09_season_2025_26.png)
**Figure 9.** 2025-26 season: Bodélé emission of the day before and visibility in N'Djamena; rules compared with the known seasons; days with dust by third of the emission, for two readings of the airport reports.

**November.** The link is weak (+0.21), and there are only 13 dust days in the 120 test days of November.

**Where does the air come from?** For each day from December to March, we follow the air backwards for 72 hours from N'Djamena (Figure 10), and we look whether it passes over the Bodélé area (15.5–18° N, 14.5–19.5° E). At 925 hPa, about 0.5 km above ground:
- 49 % of the observed dust arrives with air that passed over this area (95 % interval 42–55 %);
- 48 % arrives with air that passed to the east of it (interval 41–54 %). These days are dustier: 73–127 µg/m³ of desert dust on average, against 41–89 on the days when the air comes from Bodélé. The prediction written before the calculation was the opposite.

At 850 hPa (about 1.2 km above ground), the east dominates (67 %, interval 60–75 %). These shares do not depend on the definition of a dust day (differences of three points at most).

**But at 925 hPa this split is not robust.** It depends on where the area ends and on the arrival point, much more than the intervals above suggest:

| Share of the observed dust, 925 hPa | Air over the Bodélé area | Air to the east of it |
|---|---|---|
| Area used in this report, up to 19.5° E | 49 % | 48 % |
| Eastern edge moved to 20 / 20.5 / 21° E | 68 / 79 / 86 % | 30 / 19 / 13 % |
| Arrival point moved by 0.5° to the N / S / E / W | 65 / 44 / 34 / 69 % | 32 / 52 / 62 / 28 % |
| Centre of the depression only (16–17.8° N, 16.5–19° E) | 11 % | 82 % |

Most of the "eastern" air crosses the Ennedi, then grazes the south-eastern side of the Bodélé area: 69 % of its dust arrives by a path that passes within 50 km of the area, and 93 % within 100 km. This is little for a 72-hour trajectory.
At 850 hPa, the east still brings 54 to 67 % for the same edges. **We therefore cannot say which share of the dust comes from Bodélé.** A trajectory shows where the air passed, not where the dust was lifted.
Our map does cover the east, up to 26° E, but SEVIRI saw almost no daytime uplift there: 5 onsets east of 20° E, against 132 in the Bodélé area. Either this method misses sources in the east, or the trajectories misplace air that did pass over Bodélé.

**The link does not prove a transport from Bodélé.** From December to March, the computed emission of the day before follows the observed dust at least as well when the air did not come from Bodélé (test days, 925 hPa):

| Origin of the air | Days | Correlation with E1 (95 % interval) | Same, for equal wind along the path |
|---|---|---|---|
| Over the Bodélé area (at least 3 of 4 trajectories) | 173 | +0.37 (+0.19 to +0.53) | +0.33 |
| East of it (at least 3 of 4) | 122 | +0.63 (+0.46 to +0.80) | +0.60 |
| No trajectory over the Bodélé area | 65 | +0.51 (+0.16 to +0.80) | +0.47 |

The other two predictions written before the calculation are met, but they do not settle the question. At least 20 % of the dust arrives from the east (48 %). And when the air comes from the Bodélé area, the observed dust is 62 µg/m³ on average if Bodélé emitted the day before, against 9 if it did not.
But the same comparison, added afterwards for the days when the air comes from the east, gives the same contrast: 88 against 5.

A regression of the observed dust on the trajectory index (I2), checked season by season, would assign to Bodélé 53 % of the lower limit and 24 % of the upper limit (test days). It has the same weakness, so we do not use it as a share.

Two explanations are possible: the same strong wind lifts dust at Bodélé and elsewhere, so that E1 is also a sign of the regional wind; or the trajectories pass too close to the edge of the area to be sorted.

![Origin of the air](figures/fig10_air_origin.png)
**Figure 10.** Share of the air and share of the observed dust by origin of the air, at two heights, with the eastern edge of the Bodélé area at 19.5° E. The table above shows how much this split depends on that edge.

## 7. Inside WRF-Chem

**Set-up.** WRF-Chem 4.7.1 (Grell et al., 2005; Skamarock et al., 2019), same configuration as the first one (v2) of the PM2.5 report (ERA5, 27 and 9 km grids); only the emission changes. For the WRF wind, the threshold is 9.9 m/s (same quantile as 9.2 m/s for ERA5, set on window F5). We checked that the model
computes exactly our formula, to within 0.00 % when the output interval matches the model time step. Three two-week windows: F1 (January 2021, one dust day), F2 (March 2021, dust storms, nine dust days),
F3 (December 2021, chosen as a clean window but with eight dust days). None was used to build map A.

One difference with the AFWA runs of the PM2.5 report (v2), used here for comparison: their soil-moisture input had zero or negative values in 0.1 to 1.5 % of the land cells
of the 27 km grid and 0.3 to 5.7 % of the 9 km grid; these cells become wet within a few days and then cannot emit. Our runs have none. This can only weaken AFWA,
so the verdict "worse than AFWA" below is, if anything, conservative.

**The desert-share test** compares the simulated desert share in N'Djamena with the observed range of Section 3. It passes if the two ranges overlap.

| | F1 | F2 | F3 |
|---|---|---|---|
| Desert share: observed | 4–63 % | 59–84 % | 31–58 % |
| Desert share: our scheme | 0.8 / 1.0 / 1.2 % | 1.9 / 2.4 / 2.9 % | 2.8 / 3.6 / 4.3 % |
| Desert share: AFWA | 37 / 46 / 55 % | 37 / 47 / 56 % | 75 / 94 / 112 % |
| Test: our scheme / AFWA | failed / passed | failed / failed ¹ | failed / failed |
| Daily correlation with the measurement: our scheme | 0.04 | 0.84 ¹ | 0.83 |
| Daily correlation with the measurement: AFWA | 0.12 | 0.88 ¹ | 0.85 |

*Model shares: low / central / high, for 0.57, 0.72 and 0.86 of the finest dust size bin, the part that a BAM-1020 monitor counts as PM2.5 (PM2.5 report, Section 5.2). Same hours for the model and the measurement.
The observed range uses only the valid days (13 of 14 in F1 and F3); with these days only, AFWA gives 41 / 52 / 62 % in F1 and no result of the test changes.
With the two readings that count the fewest dust days (METAR reports only, or dust seen between 12 and 15 UTC), the lower limit is 0 in F1, where any simulation then passes, and 56 % in F2, where AFWA just passes.*
¹ *In F2, 17 of the 323 hours are storm hours marked invalid or suspect in the official file. Without the flagged hours, F2 keeps 12 days, 7 of them with dust; the observed share becomes 46–79 %, AFWA (36 / 45 / 54 %) passes,
our scheme (1.2 / 1.5 / 1.8 %) still fails, and the daily correlations fall to 0.62 (our scheme) and 0.78 (AFWA).*

![Our scheme against AFWA](figures/fig11_wrfchem_desert_share.png)
**Figure 11.** Desert share in N'Djamena: observed (grey), AFWA, our scheme, and our scheme with C corrected window by window.

**The four rules set in advance** to decide whether our scheme does better than AFWA:

| Rule | Result |
|---|---|
| M1, sources: the contrasts Bodélé / Kanem and Bodélé / north of Faya closer to MODIS than with AFWA in at least two windows of three | **not met**: 1 of 3 and 0 of 3 ² |
| M2, amount: dust column over N'Djamena closer to MODIS than with AFWA in F1 and F3 | **not met**: 89 and 162 times too low, against a factor of 2 at most for AFWA |
| M3, amount: desert-share test passed in the three windows | **not met**: no window |
| M4, timing: daily correlation not lower than AFWA's by more than 0.05 in F2 and F3 | met |

² *The second contrast was in the rule, but it was computed only on 22 December 2026. MODIS: 4.4 / 4.2 / 5.5 in F1 / F2 / F3; AFWA: 1.1 / 1.4 / 1.2; our scheme: 63 / 57 / 49. AFWA puts far too much dust north of Faya-Largeau; our scheme puts almost none,
and nothing else fills the column there, because no dust enters through the boundaries and MODIS counts all aerosols. The first contrast: MODIS 2.5 / 1.1 / 2.5; AFWA 1.7 / 1.9 / 1.9; our scheme 1.5 / 0.7 / 1.0.*

**Reading.** By the rules, our scheme is **worse than AFWA** for the amount. The desert-share test alone would be a weak argument: AFWA also fails in F2 and F3, and F1, the only window that separates the two schemes, tests almost nothing.
The dust column over N'Djamena is the strong one. The timing is as good as AFWA's, not better, and it rests on 14 days per window. One result is in favour of our scheme: the column falls from Bodélé to N'Djamena
at least half as much as in MODIS in the three windows, with AFWA only in F2. But it falls two to four times too fast.

**Too little from the start.** Over Bodélé, the model column is 33 / 16 / 47 times below MODIS in F1 / F2 / F3 (all aerosols, same passes and pixels), and 15 / 10 / 11 times below the dust seen by CALIPSO by day.

**Why too little? The "twin" test.** We applied the calibration method of Section 4 to the output of the model itself, whose true emission is known.
The method underestimates the emission by a factor of 9.8 in F1, 6.8 in F2 and 14.3 in F3. The output of the model shows three causes, which multiply each other:

| Cause of the underestimate (factor) | F1 | F2 | F3 |
|---|---|---|---|
| Time: at the satellite passes (09 and 12 UTC), much of the dust lifted in the morning is still inside the source area | 4.7 | 1.9 | 3.0 |
| Wind: the method uses the mean wind at 925, 850 and 700 hPa, which misses part of the flow of the dust layer, close to the ground | 1.2 | 2.0 | 2.7 |
| Optics: the budget assumes a mass extinction efficiency of 0.6 m²/g, against about 0.35–0.40 in WRF | 1.7 | 1.8 | 1.8 |
| **Total** | **9.8** | **6.8** | **14.3** |

In the model, the emission peaks at 09 UTC and the outflow between 12 and 15 UTC. The dust is not trapped: over each window, 78 to 93 % of the emitted mass leaves the area, and 13 to 19 % is expected to be deposited there
(output every 3 hours, so the sum is not exactly 100 %). The earlier versions said that much of the dust falls back inside the area: this is a minor effect.

The total factor changes too much from one window to another (largest / smallest: 2.1; the rule set in advance allowed 1.5), so no single correction of C is validated. To go further, we still try one value, **C × 9.8**, the geometric mean of the three factors.
It is a trial, not a calibration: it comes from the same three windows on which it is judged below.

**What is not the cause.**
- The time of emission: 06–12 UTC (07–13 local time) in the model, like the SEVIRI onsets.
- Deposition: at night, the dust of the Bodélé area is not destroyed. Of the dust present in the box at dusk or entering it during the night, 72 to 94 % leaves
  through its western and southern sides, and less than 10 % is deposited (2 to 9 % in the mass budget, 6 to 10 % expected from settling and dry deposition; Figure 12).

The problem is that nothing replaces this dust: the air arriving from the north-east is almost clean in the model, while the CALIPSO lidar sees dust in it (Figure 13).
In March 2021, the model dust is also too low in the atmosphere: mean height 0.56–0.70 km, against 0.84–1.20 km for CALIPSO.

![Fate of the dust at night](figures/fig12_night_fate.png)
**Figure 12.** Fate of the dust of the Bodélé area in the model, by day and by night: outflow, deposition, remainder.

![CALIPSO](figures/fig13_calipso_profiles.png)
**Figure 13.** Vertical dust profiles: CALIPSO lidar (black), our scheme with C × 9.8 (orange; with CAMS boundary dust in F3) and CAMS (purple), over Bodélé and to the south, by day and by night.

## 8. Dust from the boundaries

**Idea.** In our simulations, no dust enters through the domain boundaries. We ran a simulation **with no emission**, with CAMS dust
at the boundaries, then added it to our scheme with C × 9.8. Because the dust does not act on the model's weather (checked: identical weather, bit for bit),
the two simulations can be added. The sum is exact for emission, transport by the wind and deposition, but only approximate for the positive-definite
limiter of the advection scheme; we did not check it with a single combined simulation.

| | F1 | F2 | F3 |
|---|---|---|---|
| Observed | 4–63 % | 59–84 % | 31–58 % |
| Boundaries only | 5.5 / 6.9 / 8.3 % | 7.2 / 9.1 / 10.8 % | 4.3 / 5.5 / 6.6 % |
| Boundaries + C × 9.8 | 13.6 / 17.2 / 20.5 % | 25.7 / 32.5 / 38.8 % | 32.2 / 40.7 / 48.6 % |
| Desert-share test: boundaries only | passed ¹ | failed | failed |
| Desert-share test: boundaries + C × 9.8 | passed ¹ | **failed** | passed ² |

*Low / central / high as in Section 7; same hours for the model and the measurement.*
¹ *Not informative: with a range of 4–63 %, a simulation without any emission passes too.*
² *The factor 9.8 comes from the three windows themselves (Section 7). Day by day, the simulated dust is inside the observed limits on 2 of the 8 dust days.*

**Verdict: not established.** The rule set in advance asked for at least two windows out of three. It is now met on paper (F1 and F3), but only because the range of F1 has become very wide.
With the older definition of a dust day (dust seen at any time of the day), F1 is 34–63 %, the test fails there and the rule is not met.
We had also written that a verdict that changes with the reading of the observation is "not established". What is certain:
- F2, the only window with dust storms, fails in every reading: the simulated dust is below the observed limits on all nine dust days (137 µg/m³ on average, against 264–334 observed);
- the dust column over N'Djamena remains about 3 to 5 times weaker than MODIS (all aerosols; the boundary part is divided by 1.1 to 1.35, the excess of the WRF optics over those of CAMS);
- with the dust sizes of CAMS as they are, the boundaries add only 4 to 11 points of desert share.

**A reservation on the boundary dust.** Near the ground at N'Djamena, CAMS puts 41–44 % of its dust mass in its two fine classes (radius below 0.9 µm),
whereas gravimetric measurements in Bamako give a PM2.5/PM10 ratio of about 0.21 in the dry season, and PM2.5 of about 14 % of all particles (Garrison et al., 2014). Depending on whether the fine
or the total CAMS dust is right, the boundary share lies between about 1 and 12 %. The boundaries remain minor either way.

In Figure 14, the model puts the dust mostly on the right days, but in far too small amounts. On 28 March, the strongest day, it gives 325 µg/m³ of desert dust, against 655–726 observed.
The 24 March episode is almost entirely missing: 49 against 318–378 µg/m³.

![Boundaries, March 2021](figures/fig14_boundaries_F2.png)
**Figure 14.** March 2021: a) desert dust day by day, observed and simulated; b) desert share, for several values of C; c) dust column of the model against the aerosol column of MODIS.
(Same figures for F1 and F3: `figures/fig14b_boundaries_F1.png`, `figures/fig14c_boundaries_F3.png`.)

## 9. Limitations and next steps

1. **Origin of the dust:** the share that comes from Bodélé is not known (Section 6). Answering needs a transport model with the dust of each region followed separately, a larger domain, and a second method to look for sources east of 20° E, where SEVIRI sees almost none.
2. **Amount:** C must be calibrated differently and on other windows, by a direct model–satellite comparison over the source, or by a budget over the whole day with the wind of the dust layer (Section 7), and the wind law must be revisited for storms.
   With C corrected, the strongest day would give 5 to 11 Tg, against 1.18 ± 0.45 Tg/day measured during BoDEx (Todd et al., 2007).
3. **Night:** night-time uplift (dust storms from convection, mainly in summer) is ignored.
4. **Observations:** a single PM station, stopped in March 2025. Dust lifted by the wind inside the city counts as desert dust when it is seen at midday.
   Half of the dust days (135 of 272) rest on the weather codes of the SYNOP reports only. The desert share therefore depends on how a dust day is defined (Section 3), and so do two results of this report:
   the link with N'Djamena (Section 6) and the desert-share test in F1 (Section 8). The monitor cannot report more than 985 µg/m³ in strong storms.
5. **Three windows only.** F1 tests almost nothing. F2 depends on 17 doubtful storm hours for AFWA, not for our scheme.

## 10. What changed since versions 1.0.0 and 1.0.1

The earlier versions contained errors. They remain in the history of the repository; their scripts and results are in `archive_v1/`.

| Section | v1.0.0 | v1.0.1 | v2.0.0 | Reason |
|---|---|---|---|---|
| Title | "right sources, wrong amount" | same | **"satellite-based sources, wrong amount"** | the tests set in advance do not confirm that the sources are right (map from MODIS, Section 5; rule M1, Section 7) |
| Summary, 5 | sources "well placed", better than with AFWA and GOCART | sources "better placed" | **better agreement with the satellites, but modest** | +0.36 with SEVIRI, which also served to build the map; +0.21 with MODIS |
| 3 | desert share 43–70 % | 46–71 % | **35–71 %** | dust seen only in the morning or evening is often local pollution |
| 3 | — | four periods of OpenAQ shifted by one hour | **rebuilt clock** | the correction of version 1.0.1 was itself wrong; AirNow gives the start of the hour, and the two copies follow different clocks |
| 4 | failure of the map stability test given only in the Appendix | same | **given in the text** | the area north of Faya-Largeau is weak on both maps, but how weak is not well known |
| 6 | link +0.36, rule failed | +0.37, rule failed | **+0.45, +0.37 or +0.30: not established** | definition of a dust day |
| 6 | November: half of the extra aerosol of dust days is smoke | same | **removed** | with dust days defined at midday, CAMS gives 16 % of smoke, not half (PM2.5 report, Section 4.5) |
| 6 | GHCNh check | "never done" | **done afterwards** | see text |
| 6 | 2025-26 season: +0.31 | +0.31, with reservations | **+0.31, and +0.45 at midday** | second reading added |
| 6, 9 | about half of the dust comes from the east, a region missing from the map | same | **the share of Bodélé is not known (34 to 86 %)**; the map covers the east but SEVIRI sees almost no uplift there | the edge of the area and the arrival point had never been varied |
| 6 | — | — | **the link does not prove a transport from Bodélé** | same correlation, or higher, when the air did not pass over Bodélé |
| 7 | observed: F1 34–66, F2 54–78, F3 38–58 % | 34–66, 64–83, 38–57 % | **4–63, 59–84, 31–58 %** | definition of a dust day |
| 7 | AFWA in F2: 48 % | 46 %, below the observed range | **47 % (37–56), below the observed range** | clock; high factor 0.86 instead of 0.97 |
| 7, 8 | high value: 0.97 of size bin 1 | same | **0.86** | 0.97 assumed a size distribution different from the one used for the optics |
| 7 | verdict "worse than AFWA"; timing "right" | same | **the four rules are listed; timing as good as AFWA's, not better** | rule M1 and the correlation of AFWA were not reported |
| 7 | low C: "much of the emitted dust falls back inside the source area" | "still inside the area, or falls back there" | **time of the satellite passes, wind and optics; fallout is minor** | the explanation had not been checked in the output of the model |
| Summary, 7 | dust "about ten times too low" | ten times over the source | **10 to 15 times (CALIPSO), 16 to 47 times (MODIS)** | the old number dated from before the change of optics of 13/12/2026 |
| 8 | boundaries + C × 9.8: F1 fails | F1 fails, but passes in some variants | **F1 passes, but the test is not informative** | F1 has one dust day only; verdict unchanged: not established |
| 8 | boundary share 7 / 10 / 5 % | 6.9 / 9.0 / 5.5 %; between 1 and 12 % if the CAMS sizes are wrong | **6.9 / 9.1 / 5.5 %; between about 1 and 12 %** | clock; calculation now in a script |
| 9 | — | evening increase of local pollution higher on dust days (99 against 79 µg/m³) | **lower (79 against 107 µg/m³)** | clock and definition of a dust day (PM2.5 report, Section 4.4) |
| 5, 7, figures | "Djourab" | "Djourab" | **area north of Faya-Largeau** | wrong name: the Djourab lies further south, partly inside our Bodélé area |

What did **not** change: the scheme, the source maps, the calibration of C, the tests of Section 5, the factors of the twin test (their explanation changed), the night budget, the CALIPSO comparison, the trajectories themselves, and the main conclusion: too little dust.

Version 1.0.1 had already corrected version 1.0.0 after a first audit (19 December 2026): storm hours kept, dust onsets between 80 and 93 % in the morning in the four dusty windows F4, F6, F8 and F10 (not 85 to 93 %), MODIS not confirming the source map
by the rule set in advance, reservations on the 2025-26 test, part of the twin factor due to the optics, and five more decisions listed in the Appendix.
Errors of the PM2.5 report found during this work are listed in that report (Section 10).

## Code and data availability

- **Model.** WRF-Chem 4.7.1 (Grell et al., 2005; Skamarock et al., 2019). The change is in `chem/module_gocart_dust_afwa.F` (option `dust_opt = 3`):
  the AFWA driver calls a new routine, `source_dust_maison`, which computes our formula, instead of the AFWA routine `source_dust`; the AFWA masks are not applied.
  The patch and its description are in `wrf/`. The map S (map A) is written into the EROD field of the input files (`wrfinput`),
  and C is passed through the `dust_alpha` namelist parameter.
- **Analyses.** Python scripts in the `scripts/` folder. Each figure comes from a single script:
  Figure 1 `figure_situation.py`; 2, 8, 10 and 11 `figures_observation_v3.py`; 3 `debuts_soulevement_saisons.py`; 4 `carte_sources_seuils.py` (with the environment variable `JEU=AB`);
  5 `calage_amplitude.py`; 6 `schema_hors_ligne_fig.py`; 7 `carte_modis_independante.py`; 9 `figure_lien_2025_26_en.py`
  (values from `lien_2025_26.py`); 12 `figure_bilan_nuit_en.py`; 13 `figure_verif_calipso_en.py`; 14 `figure_bords_v3.py`.
  Observed range: `fourchette_observee_v3.py`; shares on the same hours (Sections 7 and 8): `parts_wrf_v3.py`; link and origin of the air (Section 6): `lien_ndjamena_v3.py`,
  `origine_poussiere_observee_v3.py` and, for the other readings of the airport reports, `lien_origine_v3.py`. The hourly PM2.5 series is built in the repository of the PM2.5 report, from the raw files deposited there.
- **Test rules.** Written and dated before each calculation in the log `PLAN_SUITE.md` (in French).
- **Data.** All public (Section 2 and references). Included in the repository: the Embassy PM2.5 series and the N'Djamena airport reports (NOAA ISD),
  enough to recompute the observed range (Section 3). The hourly dust of the model at N'Djamena is also included (`synthese/poussiere_wrf_horaire.csv`). Not included, because of their size: ERA5, CAMS, SEVIRI and MODIS images, CALIPSO, WRF input and output.
  Figures 2, 8, 10, 11, 12, 13 and 14 can be remade from the repository alone; the others need these data.
- **Checks.** The scripts in `scripts/controles/` give the numbers that came from the audit of 19 December 2026: the uncertainty of C, the overlap of the boxes and the MODIS check of Section 5,
  the share of the night, the SYNOP share in 2025-26 and its effect, the GHCNh check, the 2025-26 season at midday, the CAMS size classes and the heights of 925 and 850 hPa. Results: `synthese/controles/`.
  Four more were added after the independent review of version 2.0.0 (22 December 2026): the rules M1 to M4 (`regles_wrf.py`), the edge of the Bodélé box and the link by origin of the air (`limite_boite_origine.py`),
  the ceiling of the correlations (`plafond_correlation.py`) and the intervals of the 2025-26 season (`saison_2025_26_midi.py`).
  Two more were added during the final reading (22 December 2026): the control of the third prediction of Section 6 (`origine_emission.py`) and the causes of the low C (`jumeau_decomposition.py`; needs the WRF output).
  The soil-moisture cells of the AFWA runs and the clock of the Embassy series are checked in the repository of the PM2.5 report (`controles_entrees_modele.py`, `verifier_horloge.py`).
- **Data credits.** Contains modified Copernicus Climate Change Service information (ERA5) and Copernicus Atmosphere Monitoring Service information (CAMS) [2026];
  neither the European Commission nor ECMWF is responsible for any use of this information. SEVIRI images © EUMETSAT. US Embassy PM2.5: US Department of State,
  AirNow programme; OpenAQ (openaq.org); official 2021 file: Yarber (2025, CC BY 4.0). Airport reports: NOAA NCEI (ISD, GHCNh) and the Iowa Environmental Mesonet
  (Iowa State University). MODIS and CALIPSO: NASA (GIBS / Worldview, LAADS DAAC, Langley ASDC).

## Appendix — Decisions made after the fact

The rules of every test were written before the calculation, except for the decisions below, made after seeing results; they change what is presented.

| Date | Decision | Why | Effect |
|---|---|---|---|
| 10/12/2026 | Night excluded from the source map | false signals from cold ground on the images; the dawn confirmation rule let false onsets through | daytime map only |
| 10/12/2026 | Final map AB (ten windows) built despite the failure of the map stability test | a choice, not the outcome of the test; area north of Faya-Largeau at 3 % of Bodélé (map A) against 21 % (map B) | the tests use map A, frozen before |
| 10/12/2026 | Spatial check with MODIS ("Agreement with MODIS (where)", Section 5) | added after the SEVIRI test | supports "agrees best with both satellites" |
| 10/12/2026 | Trajectory index I replaced by I2; thresholds E1 > 0.4 and I2 > 0.3 | set after seeing the days of the windows (E1 +0.66, I +0.10); the test days were still unseen | thresholds chosen knowing their order of magnitude |
| 11/12/2026 | 2025-26: test continued although the ERA5 check (Q2) failed as written; the GHCNh check (Q1) was forgotten and only done on 19/12/2026 | Q2: data verified as not corrupted, the season was calmer in ERA5 | Section 6 reservations |
| 13/12/2026 | Kok optics adopted (size distribution of Kok, 2011, within each bin) | after the failure of the optics check (AOD computed by the model from CAMS dust, compared with the CAMS AOD); method written before the calculation | all model AODs ÷1.45 |
| 14/12/2026 | Common factor on C raised from 6.9 to 9.8 | consequence of the new optics; written before the boundary calculation, after the twin test | Section 8 uses C × 9.8 |
| 15/12/2026 | Visibility read from the METAR reports only; 6 km threshold for clear days | SYNOP reports often code 10 km by default | upper limit 67 → 70 % |
| 19/12/2026 | Storm hours kept (flagged hours with airport visibility ≤ 5 km within one hour) | rule set after seeing isolated 985 µg/m³ values on clear days | both limits up by one to three points |
| 22/12/2026 | Dust days defined at midday (09–16 UTC); each limit has its own reference days | an audit showed that 195 "dust days" rested on morning or evening reports only | 46–71 → 35–71 %; changes the link (Section 6) and the test in F1 (Section 8) |
| 22/12/2026 | 2025-26 season also read with the midday reports only | same definition of a dust day as in Section 3 | link clearer: +0.45 instead of +0.31 |
| 22/12/2026 | Clock of the Embassy series rebuilt | audit; checked with sunset and airport visibility (PM2.5 report, Section 2.1) | desert share almost unchanged |
| 22/12/2026 | Two calculations added at the final reading: the control of the third prediction of Section 6 (air from the east), and the causes of the low C (Section 7) | the prediction alone looked like a proof; the explanation of the low C had not been checked | the link stays "not established"; the low C comes from the time of the passes, the wind and the optics |
| 22/12/2026 | High aerodynamic factor 0.86 instead of 0.97 | consistency with the size distribution used for the optics | high values of the model lower by 11 % |

## References

- Garrison, V. H., Majewski, M. S., Konde, L., Wolf, R. E., Otto, R. D., and Tsuneoka, Y. (2014). Inhalable desert dust, urban emissions, and potentially biotoxic metals in urban Saharan–Sahelian air. *Sci. Total Environ.*, 500–501, 383–394. https://doi.org/10.1016/j.scitotenv.2014.08.106 (data: Particulate matter (PM2.5 and PM10) in the air in Bamako, Mali (2012–2013) [dataset], PANGAEA, https://doi.org/10.1594/PANGAEA.834195)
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
- Yarber, A. Y. (2025). AirNow PM2.5 data [dataset; official 2021 files of the US Embassy monitors in West Africa, including N'Djamena]. Zenodo. https://doi.org/10.5281/zenodo.16455539
- Data without a DOI: US Embassy PM2.5 (AirNow programme, https://www.airnow.gov; OpenAQ, site 8553); SEVIRI Dust RGB images (EUMETSAT, EUMETView); MODIS images (NASA GIBS / Worldview).
