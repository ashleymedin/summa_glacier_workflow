# Breakup basins, 21 Dec night

## ERA5
- NCAR delivers again, slowly, through "max connections reached" retries; the CDS single-level jobs for Salcha/Matanuska are not running.
- `era5_ncar_queue.sh` (started 22:34) runs one NCAR job at a time: Salcha single → Salcha levels → Matanuska single → Matanuska levels,
  single levels into `forcing/raw_data_ncar` (the folder the YAMLs read). Log: `era5_ncar_queue.log`.
- Matanuska's 99 NCAR months (Oct 2004 – Dec 2012) were in `forcing/raw_data` because `era5_until_done.sh` had no `--out`; moved to
  `raw_data_ncar`. That loop was stopped (PIDs 74770/74772/7171/88948); Salcha's own loop had died 17 Dec.
- A second NCAR job beside the queue (Salcha first-year levels, `salcha_levels_wy2005.sh`) slowed both; stopped 23:11.
- CDS pressure levels (PIDs 9278/9279, from Sep 2026 back) still run; each source skips months the other wrote.

## Valley domains
- `domain_SalchaValley/forcing` and `domain_MatanuskaValley/forcing` were links to the band domains' whole `forcing/`, so the remap
  would have written valley forcing into the band domains' `SUMMA_input`. Now real folders linking only raw_data, raw_data_ncar, raw_levels (as Slate's).
- `3dhp.gpkg` copied into MatanuskaValley (the new glacier-front reach rule, 8f32123, reads it).
- Observations: SWEML basin SWE (Salcha peak 148 mm, Matanuska 750 mm with glacier), autumn flow, _cal/_eval windows
  (`breakup_cases/obs_windows.py`), Matanuska Glacier WGMS AMCE (21 years, mean −382 mm w.e.).
- Stream shade written for both (`breakup_cases/shade_*.log`).

## Cases (cases.yaml, 1c6cf79; calibrate.py CASES salcha/matanuska)
| case | targets | notes |
|---|---|---|
| salcha_general_valley | discharge NSE, sweml_swe | silt loam sand 0.37, organic 0.3, permafrost cci |
| salcha_general_stream_valley | + stream_temperature | b 0.12 ± 0.03, ref_runoff 9.03e-9, gauge_reach 10 |
| matanuska_general_valley | discharge NSE, wgms_amce | balance_gru 2, silt loam sand 0.40, no organic mat |
| matanuska_general_stream_valley | + stream_temperature | b 0.30 ± 0.04, ref_runoff 2.24e-8, gauge_reach 7, grow |

- Stream cases calibrate to Sep 2022 because the water temperature starts in 2015; discharge is still scored WY2006-15 (cal_obs), as Lemon.
- Salcha's b of 0.12 is low: the gauge is a bridge section. Check it against the Slate/Lemon range before the stream search.
- Not built: build needs `SUMMA_input` and the cold state, which need ERA5. Once Salcha's single and pressure levels are complete:
  `setup_glacier_domain.py domains/salcha_valley.yaml --steps era5 coldstate`, then `build_cases.py cases.yaml salcha_general_valley salcha_general_stream_valley`.
- Breakup stays off (streamBreakupRatio −1); the breakup_window target is added after the discharge search.
