# Superseded files: do not use these numbers

Scripts, results and figures of versions 1.0.0 and 1.0.1, kept only to show how the results changed.

- `scripts/part_desertique_observee.py`, `scripts/borne_haute_observee.py` and their results in `synthese/`: first observed desert share, 39–67 %. When two airport reports had the same time, the program kept only one, often the SYNOP report instead of the METAR, and clear days were wrongly chosen (error of the PM2.5 report, version 1.0.0).
- `scripts/fourchette_observee_v2.py` and `synthese/fourchette_*v2*`: observed desert share 43–70 %, then 46–71 %. Days were called dust days from morning or evening reports alone, and the clock of the monitor was wrong for about half of the hours.
- `scripts/lien_ndjamena_v2.py`, `scripts/origine_poussiere_observee.py`, `scripts/recalcul_dependances_v2.py` and their results: link with N'Djamena (+0.41 at first, +0.36 as published in version 1.0.0, +0.37 in version 1.0.1) and origin of the air, with these ranges. The emission, the wind along the path and the trajectories are the same as in version 2.0.0.
- `scripts/criteres9_v2.py`, `scripts/critere_fourchette.py`, `scripts/parts_wrf_memes_heures.py`, `scripts/combiner_bords.py`, `runs_bords/`: desert share of the model against these ranges, with a high factor of 0.97 for the finest size bin (now 0.86).
- `figures/` and the `figure*_v2*.py` scripts: Figures 2, 8, 10, 11, 14, 14b and 14c of version 1.0.1.

These scripts read their input from the main folders: they will not run from here without changes.
