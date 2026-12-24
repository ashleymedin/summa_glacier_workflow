# Handoff, 23 December 2026: one set of rules, forcing fix, snow-covered tributary

Repos under `/Users/amedin/Research/SummaSundials/`: `summa` (multi-calib), `summa_bank` (worktree), `summa_glacier_workflow` (main; paths below are relative to it).
Plan: Claude Doc project `91bb44e7-a1b3-420f-bdef-b786d0ff43f8`, section "One set of rules for every basin and setup, 23 December".

## Agreed with the user

1. Fix the upland's land height. **Done**, merged into multi-calib and develop.
2. **Decided 24 Dec: the water-balance factor is not used**, in the forcing or the ranges. The range test was cancelled.
3. Ranges: general setups, upland snow 0.2-3.0 and rain 0.2-2.0. Added-data setups, Lemon and Slate too, 0.8-1.25 for both rain and upland snow (upland snow added 24 Dec; `search_for` in `runs/calibrate.py`, `precip_bounds` in `cases.yaml`). `salcha_added_valley` too. Anvil's copy has neither until it is synced.
4. If an added-data forcing needs more rain, fix that forcing before running it, from data other than the gauge's flow.
5. Then rerun 16 and 16t for all setups. **24 Dec: the user does not want the snow-growth pick rule; the forcing should be right instead.** Do not add it. Gulkana's top band still gains snow, so that is a forcing problem to solve.
6. Every new calibration uses a build with SUMMA entry -112 (sunlight on slopes) and the start files corrected 24 Dec (see HANDOFF_breakup.md). The `height2` reruns have neither.

Precipitation evidence, forcing before any multiplier (`forcing/prism.py`, `scratch/2026-12-03/lemon_forcing`):
- Lemon added: 3253 mm/yr against PRISM's 4459 (x1.37, most in September to November) and 4269 at the Long Lake SNOTEL. Too dry on both. PRISM tried 24 Dec, not adopted (below).
- Slate added: 556 mm/yr against PRISM's 517, runoff about 390. No sign it needs more.
- Gulkana added: 1851 mm/yr against PRISM's 1103. No sign it needs more.
- Wolverine added: 1890 mm/yr, scaled to the 990 m gauge, against PRISM's 4070. The sources disagree.

**User's rule, 24 Dec: gauges set rain and all precipitation off the glacier; stakes set only snowfall on the ice.** No stake factor or gradient on rain, also in a basin with no gauge. `precipElevGrad` (stake-fitted) still scales all precipitation about each band's mean height; the user may keep it.

Rules and bounds must be identical for every glacier, and for added-data and general setups apart from the rain range in 3. If added data seems to need something different, fix its forcing. Reservoir constants (searched everywhere), albedo rules and Gulkana's air cooling stay as they are.

## Waiting on Anvil (ssh `anv`)

| Job | What | Estimated start, seen 23 Dec |
|---|---|---|
| 22888231 | eval-r16 | 24 Dec 14:15 |

- **Do not run `sync.sh` on Anvil until 22888231 has finished**: it would push the new channel widths into cases that job evaluates.
- The other queued jobs (Salcha, ida12, oos12, grid_*) are not part of this work.

## Round 17, submitted 24 December (`scratch/2026-12-24/r17/`)

Rounds 16 and 16t again on Wolverine, Gulkana and Lemon with the current forcing, ranges, widths and start files, SUMMA bc480014 (`../summa_r17`, Anvil `~/models/summa_r17`; do not rebuild or remove). 17 is `calibration_r17[_s43]`, 17t `onestage_17t` and `onestage_s43_17t`. 17t uses the side-channel cases for Wolverine and Lemon. Do not submit these again.

| Where | What |
|---|---|
| Laptop, `run3.sh`, log `run.log`, paused by `pause.sh` from Sat 26 Dec 07:30 to Sun 27 Dec 20:00, then on mains power only, to Wed 30 Dec 07:30 | 17 on Lemon general; then every 17t seed 42 with `f_impede` searched (`stream_ice`), once `r17/ice_ready` holds the path of the SUMMA 47f7aeea build; then 17 on Lemon added once `r17/lemon_ready` exists |
| Laptop, `gulk_b.sh`, log `gulk_b.log`, from Thu 24 Dec 23:33 | 17 again on Gulkana added, both seeds (`calibration_r17b[_s43]`), with the new glacier snowfall ratios below; replaces its first 17 **Done Fri 25 Dec 04:14: pick 454 (r17b), now in glacier.tex and its figures.** |
| Anvil 22933401, 22933405 | 17t on Lemon, seeds 42 and 43 |
| Anvil 22933402 | 17 on Lemon, in case the laptop does not get to it: cancel if it does |
| Anvil 22933403, 22933404 | 17t seed 43 on Wolverine and Gulkana |

- Every search is evaluated. On the laptop its pick is also rerun, and `table.txt` (scores, parameters, limits) and `months.txt` (water temperature error, flow and aquifer share by month) are rewritten. For Anvil's, fetch, rerun the picks, then run `table.py` and `months.py`.
- Anvil's jobs read their own copy, `/anvil/scratch/x-avanb/gw17` (`anvil/sync.sh`), so the older copy can be synced as soon as eval-r16 ends.
- **Until the laptop run ends, do not change** the `summa_inputs` or forcing of the Wolverine, Gulkana and Lemon cases it runs, or `runs/calibrate.py`: every trial reads them. Keep other laptop jobs small.
- Gulkana's glacier snowfall ratios now count from the USGS summer minimum (`stake_summer_end`): 0.678, 1.060, 1.268, gradient 0.00165, in `gulkana_added_10b`, `gulkana_stream` and Anvil's copy. To rerun a pick from before, pass `--inputs` with the case's `summa_inputs_visitsnow`. Lemon's do too since 24 Dec night (`lemon_grus_snow`, `lemon_stream_trib` and Anvil's copy; up 0.4-4%). Wolverine's still count from the fall visit (under 1% apart).
- User, 24 Dec night: `f_impede` (2-14) is searched in every 17t and in no 17. The first Wolverine 17t, without it, was stopped (`onestage_17t_partial_noimpede`). 17t runs on `summa_r17f` (47f7aeea) with `--search stream_ice`, on the laptop and on Anvil (gw17's `env.anvil.bash` picks the build by job name).
- A search cut off continues with `calibration.resume` set to its calibration.nc.
- `aquiferBaseflowRate` is not settled by flow and mass balance: Wolverine's 17 picks span 9e-7 to 3e-2 m/s at flow NSE 0.81-0.86.

## Changed 24 Dec by the breakup session (user's decisions)

- `funcSoilWet` corrected in SUMMA (362221aa, entry -113, on multi-calib; `summa/bin` rebuilt 24 Dec). Wolverine, Gulkana and Lemon picks do not change (NSE to 0.01); permafrost ground does.
- Added-data forcing is corrected to stations in every basin, SNOTEL where there is no weather station (README step 6). `slate_added` and `slate_added_valley` read `station_corrected` now. `slate_added_stream` and `slate_added_stream_valley` were rebuilt and spun up on it on 24 Dec.
- Resubmit the Slate searches on an entry -113 build.

## Next steps

1. Done 24 Dec: Lemon's rain follows its gauges (last section).
2. Slate valley searches 22888196, 22888197, 22888201 were cancelled 24 Dec; resubmit on an entry -112 build with the corrected start files and the tighter rain range.
3. Rerun 16 and 16t. Compare with the earlier picks rerun with label `height2`: flow with `forcing/score.py`, melt dates with `scratch/2026-12-22/season_truth/snow_truth.py`, snow growth with `snow_rule/ratio.py` and `snow_rule/bands.py`.
4. Then redo:
   - `glacier.tex`: numbers and figures
   - `glacier_forcing_runs.tex`: 16t tables (Lemon's and Slate's added-data rain range is 0.8-1.25) and figures, and the start and end HRU, GRU and reach maps with the tributary

## Ask the user

- After the new 16t: should the tributary stay in both Wolverine setups? It helps added data but not general. The user said on 23 Dec to decide after that run.

## Code

- `summa` multi-calib holds everything below, built, and matches the branch to rounding on Wolverine picks 464 and 1048. develop has the land-height commits only: it has no stream domain, so no `streamSnowWidth`.
- mizuRoute reads each reach's roughness and width: 2b976a06 on multi-calib, 2bcfd4ba on develop.
- `summa_bank`, branch `upland-height`, merged; the worktree is no longer needed for the range test. Built locally and on Anvil (`~/models/summa_bank`):
  - 95edb688: upland snow over a narrow reach, parameter `streamSnowWidth` in m, 0 = off (this is `bank-snow`)
  - 48ac21de, 92c0abd7: upland keeps its own elevation, slope and aspect as ice changes, and through a start file
- Workflow `cases.yaml`: stream widths at the USGS fit at mean flow in all six basins since 24 Dec: Wolverine 15.3 m, Gulkana 9.3, Lemon 15.9, Slate 10.5, Salcha 71, Matanuska 65 (`scratch/2026-12-24/usgs_widths`: compare.py, apply.py, finish.sh; earlier picks and reruns used the old widths); Wolverine, Gulkana, Lemon and Slate stream cases spun up again, tributary cases rebuilt from them. The valley cases, Salcha's and Matanuska's are not spun up; new cases wolverine_delta_trib, wolverine_general_trib, lemon_stream_trib, lemon_general_trib (`scratch/2026-12-23/tributary/build.sh`).

Nothing is pushed. `git status` in the workflow shows other sessions' files (plots, nhd.gpkg, r16/run.sh, Salcha, Matanuska); leave them.

## Results so far (16 and 16t picks rerun, nothing refitted)

Water temperature RMSE, K, to September 2022 / after:

| Setup | Measured width | Plus tributary |
|---|---|---|
| Wolverine added | 0.44 / 0.47 | 0.39 / 0.38 |
| Wolverine general | 0.60 / 0.82 | 0.69 / 0.85 |
| Lemon added | 1.01 / 0.86 | 0.95 / 0.80 (before the land-height fix) |
| Lemon general | 0.95 / 0.78 | 0.88 / 0.75 (before the land-height fix) |

Gulkana has 0.1 km of mapped side channel, too little for a tributary. Slate already has a reach in each GRU.

Water-balance factor, a diagnostic only: one multiplier on rain and upland snowfall that makes WY2006-15 flow volume match the gauge (`scratch/2026-12-23/forcing/water_factor.py`). It is fitted to 2006-15, so only later years test it. Recomputed 23 Dec from `height2` runs of every pick, all on merged multi-calib (`land_height/rest.sh`), and run as label `factor2` (`forcing/factor2_run.sh`). Flow NSE WY06-15 / after, nothing refitted:

| Setup | Pick | Factor | Without | With |
|---|---|---|---|---|
| Wolverine added | 464 | 1.69 | 0.83 / 0.83 | 0.87 / 0.85 |
| Wolverine general | 392 | 0.61 | 0.88 / 0.84 | 0.87 / 0.84 |
| Gulkana added | 261 | 1.42, run at 1.5 | 0.80 / 0.73 | 0.82 / 0.72 |
| Gulkana added | 434 | 1.56, run at 1.5 | 0.87 / 0.73 | 0.86 / 0.77 |
| Gulkana general | 461 | 2.39 | 0.89 / 0.71 | 0.89 / 0.75 |
| Lemon added | 819 | 1.56 | 0.67 / 0.62 | 0.76 / 0.73 |
| Lemon general | 625 | 1.67 | 0.75 / 0.72 | 0.75 / 0.72 |
| Slate added | 1125 | 1.27 | 0.39 / 0.41 | 0.33 / 0.39 |
| Slate general | 1137 | 1.42 | 0.43 / 0.44 | 0.08 / 0.23 |

Snow with the factor: only Gulkana's top band (2030 m, 2.4 km2) grows. Growth WY06-15 against snowfall (`snow_rule/bands.py`): Gulkana added 9% (261 at 1.4), 12% (434 at 1.45), 16-17% (both at 1.5); general 4%. The first two runs predate the start-file fix. 

Days the model melts out after the images, lowest to top band, without / with the factor: Wolverine added -1, -12, 21 / -1, -12, 20; Wolverine general 1, -19, -2 / 7, -14, 7; Gulkana added 261 -1, -10, 12 / 6, -3, never bare; Gulkana general 3, -2, 35 / 1, -5, 18. PRISM was tried as a common fix and gives Gulkana too little (1.1 m against about 2.1 m needed).

Water temperature RMSE, K, to September 2022 / after, without and with the factor: Wolverine added with the tributary 0.39 / 0.38 and 0.39 / 0.39; Wolverine general with it 0.69 / 0.85 and 0.61 / 0.79; Lemon added 1.01 / 0.86 and 1.05 / 0.89; Lemon general 0.96 / 0.78 and 1.08 / 0.91.

## Open questions

- **Lemon** is 0.9 to 1.5 K cold in June and July, worst on dry days. A wider channel is ruled out: 11 m in the lower 900 m, about 7 to 10 m above, on the 2017 image, against 16 m in the model (`scratch/2026-12-24/lemon_width/`).
- **Slate**'s thawed ground and winter flow: causes found 24 December (last section); the fixes wait for the user.
- **Upper-band snow** still melts out late even with the factor.
- **Wolverine**'s modelled front timing.

## Working rules that caught us out

- No bug fixes in the papers: only method, calibration rules and data. The land-height sentence was removed from `glacier.tex` at the user's request.
- Never launch stage 2 or `--pin-trial`. Kill by PID only. Never push. No Claude attribution in commits.
- Wolverine before Gulkana everywhere.
- In `rerun_trials.py`, `--pin` is for searched parameters and `--set` for the rest. Local reruns use `SUMMA_DIR=.../summa`; examples are `forcing/factor_run.sh` and `tributary/run.sh`.

## Upland snow at Gulkana's top band, 24 December (`scratch/2026-12-24/upland_snow/`)

- Both setups multiply upland snowfall by about 2.7 (added 434: 2.67, general 461: 2.66). The added forcing is already raised by the gauges, so its top band gets 3,680 mm a year against general's 2,240 and the ice's 2,095. General piles up too, but less.
- At the same snowfall (about 2,070 mm, WY2006-15) added gains 11% a year with slope sunlight (16% without). With general's wind it gains 2%; general's other weather adds nothing.
- Do not copy general's wind: the 1,725 m station has only 1.06 of the 1,480 m wind, and no more in summer, so the added wind (3.6 m/s) holds as far up as there are data and general's (4.9) looks too strong.
- Images show the top band half bare about 5 July (4 years). Pick 261, multiplier 1.07, melts out 12 days later than that; the middle band melts out 10 days too early. So the top band holds too much snow and the middle too little.
- User, 24 Dec: no water-balance factor, no snow sliding (too complicated), no image searches for channel widths (perhaps in added data later). Widths come from the USGS gauge measurements.
- Decided 24 Dec: upland snow 0.8-1.25 on the added-data setups, as rain. Picks outside it: Gulkana 434 (2.67), Wolverine's (1.71, 1.64).

## Lemon added-data precipitation scaled to PRISM, 24 December (`scratch/2026-12-24/lemon_prism/`)

- PRISM against the gauges (`gauges.py`): Juneau airport x1.03, Long Lake x0.90, both recording in PRISM's 1981-2010 period; Heen Latinee (640 m, from 2015, so independent) x1.92. PRISM may be far too wet at Lemon.
- `build.py` scales each HRU and month to PRISM (x1.20-1.49 a year) and keeps the glacier snowfall at the stakes'. Pick 819 on the slope sunlight build, nothing refitted (`run.sh`, labels sun, prism, prism1):

| Run | Flow NSE WY06-15 / after | Volume | Water RMSE, K |
|---|---|---|---|
| control | 0.67 / 0.62 | 0.81 / 0.76 | 0.99 / 0.85 |
| PRISM, 819's multipliers | 0.74 / 0.71 | 0.99 / 0.91 | 1.05 / 0.89 |
| PRISM, multipliers at 1 | 0.71 / 0.67 | 0.91 / 0.85 | 1.04 / 0.88 |

- The volume closes partly in the wrong season (`monthly.py`), model over gauge WY06-15, control -> PRISM: July 0.69 -> 0.83, August 0.66 -> 0.73, September 0.71 -> 0.97, October 1.32 -> 1.90, November 1.78 -> 2.35, December 2.50 -> 2.99. Lemon lacks water in July and August and already has too much from October to March.
- Snow stays on the upper bands 7-9 days past the images instead of leaving 4-8 days early; lower bands improve but still melt out 18-22 days early. No band piles up snow.

## Lemon's missing July and August water, 24 December (`scratch/2026-12-24/lemon_summer/`)

- The gap is rain, not melt. WY06-15 summer balance at Lemon Creek Glacier is -3.89 m against -3.81 at the stakes (`stakes.py`). In July and August the model is about 3 mm/day short after five dry days and 27-31 mm/day short after 40 mm of rain in three days (`days.py`).
- Added-data rain is raw reanalysis. The stakes put snowfall at 1.62 times it on the main glacier, 1.43 as the basin mean of the HRU factors (`station_corrected/corrections.csv`). The creek carries 1.5-1.7 mm within five days per mm of rain applied in July-September (`events.py`); that uses the gauge's flow, so it is a check only.
- The model also holds rain back: 0.4-0.6 mm within five days per mm applied, the rest in the upland aquifer and glacier stores, which feeds the October-March surplus (`stores.py`). 819's firn constant is at the top of its range (1.72 of 1.73).
- Trials on pick 819, slope sunlight build, nothing refitted (`run.sh`). Faster stores: glacStor_k* 0.4, qSurfScale 1.5, set by hand inside their ranges:

| Run | Flow NSE WY06-15 / after | Volume | July, August, September, December | Water RMSE, K |
|---|---|---|---|---|
| control | 0.67 / 0.62 | 0.81 / 0.76 | 0.69, 0.66, 0.71, 2.50 | 0.99 / 0.85 |
| rain 1.43 | 0.72 / 0.68 | 0.89 / 0.84 | 0.72, 0.71, 0.81, 2.75 | 0.98 / 0.84 |
| faster stores | 0.74 / 0.69 | 0.80 / 0.76 | 0.74, 0.69, 0.72, 1.77 | 1.04 / 0.91 |
| both | 0.80 / 0.76 | 0.88 / 0.84 | 0.78, 0.75, 0.83, 1.94 | 1.03 / 0.89 |

- July and August are still about a quarter short with both. Stake snowfall can include blown and avalanched snow, so 1.43 may be high for rain; the trial used one factor everywhere, not one per HRU.
- Scaling rain by each HRU's stake factor was tested next and rejected (user's rule at the top: gauges, not stakes).

## Lemon's rain, stakes against gauges, 24 December (`scratch/2026-12-24/lemon_rain/`, `rain_gauges/`)

- Lemon does have a rain gauge: the USGS 1280 m station, 18 July to 30 September 2026 only, 1.9-2.1 times the airport after undercatch (`scratch/2026-11-26/lemon1280/rain_grad.py`), about 1.3-1.4 times the forcing there against the stakes' 1.7 for snow.
- Pick 819 with rain scaled in the forcing (`build.py`, `run.sh`), rain multiplier 1, nothing refitted. Basin rain 1948 mm/yr with the stakes, 1566 with the gauges (airport by month, raised to the 1280 m ratio), 1656 now. "Fast" is the faster stores above:

| Run | Flow NSE WY06-15 / after | Volume | July, August, December | Water RMSE, K |
|---|---|---|---|---|
| now | 0.67 / 0.62 | 0.81 / 0.76 | 0.69, 0.66, 2.50 | 0.99 / 0.85 |
| gauges | 0.66 / 0.62 | 0.79 / 0.74 | 0.68, 0.65, 2.40 | 0.99 / 0.86 |
| stakes | 0.71 / 0.68 | 0.86 / 0.82 | 0.72, 0.71, 2.65 | 0.99 / 0.85 |
| gauges, fast | 0.74 / 0.69 | 0.78 / 0.74 | 0.75, 0.70, 1.61 | 1.04 / 0.92 |
| stakes, fast | 0.80 / 0.76 | 0.86 / 0.81 | 0.78, 0.75, 1.77 | 1.05 / 0.91 |

- Slate, Salcha and Matanuska: forcing over gauge catch, May-September (`rain_gauges/compare.txt`, no undercatch correction): Slate 1.16 at Coldfoot; Salcha 1.50 at 475 m, 0.98 at 850 m; Matanuska 2.51 at Palmer, 1.73 at Spring Creek, 0.83 at 820 m (gauges 16 km or more off).
- **User, 24 Dec: the rain gauge, not the stakes.** Done for `lemon_grus_snow`, `lemon_stream_grus` and `lemon_stream_trib`: `gauge_rain: rain` and `rain_grad: 0.00066` in `domains/lemon_creek_grus.yaml` (`--gauge-rain-only`, rain alone; snowfall and every other variable are unchanged, `lemon_rain/install.py check`). Precipitation by HRU goes from 3093-3348 to 2761-3620 mm/yr. The old forcing is `station_corrected_rawrain`. Cases spun up again and the tributary case rebuilt by `lemon_rain/rebuild.sh`.
- July and August stay about a third short with the gauge rain and 819's stores, so the new search has to make that up inside its ranges, or the gap stays.
- Anvil has the old Lemon forcing until it is synced.

## Ready to search? 24 December (`scratch/2026-12-24/precip_grad/`, `slate_respin/`)

- Anvil has the current SUMMA in `~/models/summa_r17` (bc480014, entry -113, corr metric included), so one build serves every setup. Cases are not synced: eval-r16 (22888231) first.
- `precipElevGrad` stays (user). At 0, basin rain and snow change by 1-3% and flow NSE by 0.01 at most (Wolverine 464, Gulkana 261). Gulkana's gauges at 1480 and 1725 m give 0.0013 per m for June-August rain and 0.0006 over all hours, against the stakes' 0.0019.
- Gulkana added: pick 261 is inside the 0.8-1.25 ranges, NSE 0.80 / 0.73, volume 0.85 / 0.94, and no band carries snow over by 2015.
- Wolverine added: pick 464 with rain and upland snow both at 1.25 instead of 1.21 and 1.71, nothing refitted (label cap125): NSE 0.84 / 0.84, volume 0.90 / 0.93, against 0.83 / 0.83 and 0.94 / 0.98. The new range is enough.
- Slate: the soil fix cools the spun-up ground by 1-2 C, but it still thaws: 3 m is at -0.1 to 3.2 C against -1.1 to -3.6 on the map, and the Coldfoot borehole is near -1 C at 21-28 m to 2022 (`slate_respin/ground.py`). Not ready.

## Slate's ground and winter flow, 24 December (`scratch/2026-12-24/slate_ground/`)

Slate added pick 477 from the permafrost map's start, WY2006-15, entry -113 build, nothing refitted (`run.sh`, `run_fi.sh`, `run_mp.sh`; read with `profile.py`, `thaw.py`, `water.py`, `flow.py`). Its rain multiplier is 1.57, outside today's range. Not tested on the general setup or the stream cases.

- The 1-3 C ground at 3 m came from the stream cases' spin-up (WY2005 30 times, default parameters). From the map's start, 477 stays frozen at 3 m for ten years, but the tundra only just (-0.3 C).
- Tundra snow: the added setup gives all snow Coldfoot's forest value, 0.06 W/m/K. On the tundra HRUs, 3.25 m mean -0.2 to -0.4 C at 0.06, -1.3 to -2.0 at 0.12, -3.2 to -3.9 at 0.20; map (2 m) -2.2 to -3.7. About 0.16 fits (interpolated, not run). HRU 3 thaws 0.5-1.0 m at 0.20, map 0.78.
- Winter flow: 110-250 mm/yr drains through frozen soil to the aquifer. Two paths: `f_impede` 2 on volumetric ice (CLM's 6 on ice over porosity is about 14 here), and macropore flow, which `soilLiqFlux.f90` adds after the ice factor, so ice never slows it. Closing one alone does little; both together stop it:

| Tundra 0.20, and | Jan, Feb, Mar, Dec flow, m3/s (gauge 0, 0, 0, 0.03) | Drainage, tundra HRUs, mm/yr | NSE |
|---|---|---|---|
| nothing else | 0.28, 0.17, 0.13, 0.43 | 180-239 | 0.46 |
| f_impede 14 | 0.22, 0.13, 0.10, 0.33 | 179-240 | 0.45 |
| k_macropore 1e-8 | 0.41, 0.24, 0.17, 0.73 | 167-223 | 0.44 |
| both | 0.05, 0.00, 0.00, 0.04 | 0 | 0.42 |

- k_macropore 1e-8 is a test, not a fix: it also closes the macropores of thawed soil. The fix would put the ice factor on the macropore term in SUMMA.
- Still off with both: June 2.5 against 4.3, August 4.6 against 2.9.

## Where the ground starts, 24 December (`scratch/2026-12-24/gulkana_ground/`)

User's rule: by HRU, the upland soil starts from the permafrost map where the map has permafrost, and from the spin-up elsewhere; glacier ice, debris and wetlands are always spun up. `spinup.py` does it for cases with a `permafrost:` key (`soil_permafrost.py --onto`; `check_onto.py` tests it). An HRU ESA CCI covers under half takes the nearest covered HRU below it. A stream HRU takes the lowest land HRU of its GRU. No case has been spun up again with it.

Round 17's balanced Gulkana picks (added 414 s43, general 381), WY2006-26, from today's start (ctl) and the map's (map), read with `compare.py`:

| | NSE WY2006-15 | NSE WY2016-26 | Balance score |
|---|---|---|---|
| added, ctl / map | 0.856 / 0.860 | 0.774 / 0.775 | 406.1 / 406.0 |
| general, ctl / map | 0.867 / 0.861 | 0.718 / 0.717 | 356.9 / 357.0 |

- The mapped ground does not last: 3.25 m thaws and matches ctl by WY2011 on HRU 1 and WY2013-15 on HRU 2 (+1 to +4 C after). HRU 3 stays at or just below 0 C.
- So the start does not decide Gulkana's flow or balance, and round 17 stands. The warm ground comes from the simulated climate at the surface (HRU 1 surface +1.5 to +4 C, map -1.5 C).
- Not tested: the stream cases, where ground temperature feeds the stream.

## Macropore flow through frozen soil, 24 December (`scratch/2026-12-24/macropore_ice/`)

SUMMA let macropore flow run through frozen soil: no ice factor on it (cfc0fca9), and it opened on the liquid head, which counts ice as soil, not on the liquid water (e4d14e17). Merged to multi-calib 24 December with f_impede 2, `summa/bin` rebuilt; on develop as cc446f1f; built as `summa_r17f` (47f7aeea) here and `~/models/summa_r17f` on Anvil; derivatives match finite differences. Slate 477 (tundra snow 0.20) and general 437, nothing refitted, WY2006-15 (`run.sh`, `jobs*`, `flow.py`, `leak.py`, `ground.py`):

| f_impede with both | Slate January, m3/s (gauge 0; before 0.28) | Slate NSE (before 0.46) | Gulkana general NSE (before 0.867) |
|---|---|---|---|
| 2 | 0.37 | 0.43 | 0.867 |
| 4 | 0.37 | 0.45 | |
| 7 | 0.32 | 0.47 | 0.857 |
| 10 | 0.14 | 0.42 | 0.834 |
| 14 | 0.04 | 0.41 | 0.811 |

- At 2 (every case's value) the general Wolverine and Gulkana picks of round 17 do not change. Wolverine general at 14: 0.856 to 0.863.
- The first fix alone at 14 leaves 0.27 in January: about 100 mm/yr drains July to October through a base that stays frozen.
- Valley-floor layout with the same picks: NSE 0.03-0.05 lower in both setups, same seasonal shape; not searched on its own.
- Slate general ground is -5 to -6.5 C (map -1 to -3.6) with 0.69 of the gauge's volume and 1.7 m3/s in May (gauge 5.7).
- f_impede is not settled. It is 2 in every case.
- `last.sh`: at 2 with both fixes, both Lemon round 16 picks (added 465, general 195 s43) and the added-data Wolverine 423 and Gulkana 414 picks keep NSE and volume to 0.001. Lemon's balance scores were not written (missing in the controls too).

## Slate's general pick, 24 December (`scratch/2026-12-24/r17f/`)

- The cold ground and missing flow of the general setup are its pick, r16 trial 437: snowfall multiplier 0.37, peak snow 15-43 mm a year against SWEML's 178-297. The snow target is SWEML's correlation, blind to the amount: it spans 0.888-0.914 along the front, and the span-scaled balanced rule gives up discharge NSE 0.61 to 0.29 for it. Raw ERA5 brings about 190 mm of cold-season precipitation a year.
- Best-discharge trial 374 (seed 43): snowfall 0.75, rain 1.6. Rerun from the map's start with `slate.sh` (label snow75).
- Result (437, then 374, both on the fixed macropore flow at f_impede 2): NSE 0.26, 0.60; volume 0.69, 0.89; May 1.7, 4.1 m3/s (gauge 5.7); peak snow 15-43, 37-109 mm; ground near 3 m, WY2006-08, -5.4 to -6.2, -2.2 to -3.3 C (map -1.1 to -3.6). Still short in June (1.6 against 4.3).
- Added 477 with tundra 0.16: tundra ground -2.9 to -3.5 C in WY2006-08, -2.1 to -3.0 in WY2013-15 (map -2.2 to -3.6); forest warms from -1.1/-1.3 to -0.2/-0.4 (map -1.1 to -1.6). NSE 0.42, as at 0.20 (0.43).
- Proposed rule, not decided: NSE and correlation both have 1 as their ideal, so take the distance to 1 without scaling by span; that picks 374.
- A new Slate general search with this target and rule will land in the same place. The target or the rule has to change first (user's decision); its search is on hold.
- Added data: `tundra_snow_k: 0.16` (cases.yaml) puts 0.16 W/m/K snow on the tundra HRUs, forest 0.06, in all four added cases.
- `spin.sh`: the four stream cases spun up again on summa_r17f, permafrost HRUs from the map.
