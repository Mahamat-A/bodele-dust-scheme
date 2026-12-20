# Change to WRF-Chem 4.7.1

- `our_scheme.patch` — the only change to the model, in `chem/module_gocart_dust_afwa.F` (`dust_opt = 3`).
  The call to the AFWA routine `source_dust` is replaced by `source_dust_maison`, which computes
  flux = C × S × U³ (1 + Ut/U) (1 − Ut²/U²) with the 10 m wind U, if U > Ut = 9.9 m/s (threshold for the WRF wind;
  9.2 m/s for ERA5) and the top-layer soil moisture is ≤ 0.10 m³/m³.
  The AFWA vegetation, roughness, soil-type and snow masks are not applied; only the water mask is kept.
  The patch also contains a one-line change to the AFWA β formula from report v1.0.0; it is inactive here,
  because `source_dust` is no longer called. It is not a bug fix: the WRF code follows the form of Marticorena and Bergametti (1995),
  and it is the formula printed in LeGrand et al. (2019) that differs from it; the comment "LeGrand 2019" in the patch refers to that printed formula. Comments in the patch refer to a local note that is summarised in this file.
- **Source map S** — written into the EROD field (bin 1; bins 2–3 set to 0) of `wrfinput_d01` and `wrfinput_d02` after
  `real.exe`, with `scripts/appliquer_erod_maison.py`, from `synthese/carte_sources_1deg_A5fen.npy` (map A).
- **Amount C** — passed through the namelist parameter `dust_alpha` (C = `dust_alpha` × 10⁻¹¹; 2.74 here).
- `namelist.input.F2_our_scheme` — March 2021 run with our scheme.
- `namelist.input.F2_boundaries_only` — March 2021 run with no emission (`dust_alpha = 0`) and CAMS dust at the boundaries
  (`have_bcs_chem`), written by `scripts/ecrire_bords_cams.py`.
