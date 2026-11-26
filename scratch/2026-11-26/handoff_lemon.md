# Lemon Creek handoff (26 Nov 2026, evening)

Workflow repo `~/Research/SummaSundials/summa_glacier_workflow`, python `/Users/amedin/miniconda3/envs/glacier/bin/python`. New-code builds use
`SUMMA_DIR=../summa_adv` (fd892832, the advective-heat code; same physics as `summa_r10`). Commit locally, never push, no attribution lines.

## Decided

- **Rain rise above the gauge (`rain_grad`)**: kept for Lemon. The gauge is Juneau Airport at 6 m and the HRUs average 440-1290 m.
  Wolverine and Gulkana drop it in round 10b. Record: `scratch/2026-11-26/DECISIONS_precip_rise.md`.
- **Upland snow rise (`upland_snow_grad`)**: the paired test on the new code favours keeping it (user still to confirm). It ran as cheap searches,
  12 x 8, seed 42, `--name cheap_adv`, script `scratch/2026-11-25/lemon_pair_adv.sh`, then evaluated.
  Results are in `runs/lemon_grus{,_snow}/cheap_adv_evaluation/evaluation.csv`. Best trials at matching balance RMSE:

  | case | trial | KGE cal | balance cal | KGE eval | balance eval |
  |---|---|---|---|---|---|
  | lemon_grus_snow (rise) | 72 | 0.827 | 297 | 0.771 | 270 |
  | lemon_grus (flat) | 74 | 0.784 | 299 | 0.684 | 275 |

  The rise also fits Hugonnet better (Thomas Glacier misfit about 7,000 against 13,000-23,000).
  Old code (bf5ddb11) had shown no gain from the rise; those inputs are kept as `runs/lemon_grus/summa_inputs_bf5ddb11`.
- Once confirmed: add the upland snow note to `coldstream/streamtemp/glacier_forcing_runs.tex` (near line 796) and update the decision record.

## Open: rain gradient from the 1280 m station

- The USGS station 582202134215701 at 1280 m has hourly precipitation from 17 Jul 2026
  (`data/domain_LemonCreek/observations/stations/1280/LVL2/lemoncreek1280_hourly_LVL2_2026.csv`).
- NOAA ISD has no Juneau Airport hours after Aug 2025, so the airport's GHCN-Daily (USW00025309) is used:
  `scratch/2026-11-26/lemon1280/{compare.py,airport_daily_2026.csv}`.
- 18 Jul-30 Sep 2026, as caught: 1280 m 507 mm against the airport's 300 mm, a ratio of 1.69 (Jul 2.13, Aug 1.40, Sep 1.86).
  Daily r 0.79; single storms range 0.6-3.
- The forcing uses `precipElevGrad_per_m` 0.0012 from the stakes, giving `rain_multiplier_above_gauges` 2.54 at the 1291 m HRU
  (`data/domain_LemonCreek_grus/forcing/SUMMA_input/station_corrected/corrections.csv`).
  The station implies about 1.75-1.85 after undercatch, a gradient of about 0.0006/m.
- Proposal (not approved yet): take Lemon's rain gradient from the station and keep the stakes' gradient for snow. That needs an option in
  `correct_forcing_to_station.py` and a rebuild of the Lemon forcing and cases.
- `upland_snow_grad` reuses `rain_multiplier_above_gauges` (`build_cases.py` set_glacier_snowfall), so changing the rain gradient changes
  the upland snow rise too. Rerun the pair on the new forcing afterwards.
- Caveats: one late summer, mostly September, and nothing on snow.
- ERA5 for Lemon ends 2026-07 (NCAR); the CDS download to `raw_data` is still running. Until it completes, the forcing can't be compared
  against the station.

## Queued: Lemon general in 3 GRUs

- Case `lemon_general_grus` in `cases.yaml`: domain `domains/lemon_creek_general_grus.yaml`, raw ERA5 with CHELSA, targets discharge
  (WY2006-15 cal, WY2016-20 eval, as lemon_grus) and wgms_amce on GRU 3, plus Hugonnet for GRUs 1 and 2.
- Its domain was never finished: the settings were still 1 GRU of 3 HRUs. `attributes.nc`, `coldState.nc` and `trialParams.nc` were copied
  from `data/domain_LemonCreek_grus`, then the hrus, vegetation, zonal and coldstate steps were rerun (commit 5f4ba10).
  The old settings are backed up in this machine's $TMPDIR only.
- `scratch/2026-11-26/lemon_general/run.sh` (PID 14019) waits for round 10b's `r10b/run.sh` (PID 39172, about 21:00-22:00).
  It then spins up, calibrates 12 x 8 seed 42 `cheap_adv` and evaluates. Logs: `runs/logs/2026-11-26lg/`; run log `scratch/2026-11-26/lemon_general/run.log`.
- The only earlier general result is 1-GRU `lemon_general/default` on the old code: KGE 0.50 cal / 0.51 eval, flow 75% of observed,
  May and Aug-Sep low.

## Still to do (from before)

- Full Lemon calibration (32 x 15, two seeds) once the forcing is settled.
- Never commit the other session's files.
- Remove the temporary SUMMA worktrees (`summa_next`, `summa_adv`) when done.
