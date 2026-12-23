# Handoff, 23 December 2026: one set of rules, forcing fix, snow-covered tributary

Repos under `/Users/amedin/Research/SummaSundials/`: `summa` (multi-calib), `summa_bank` (worktree), `summa_glacier_workflow` (main; paths below are relative to it).
Plan: Claude Doc project `91bb44e7-a1b3-420f-bdef-b786d0ff43f8`, section "One set of rules for every basin and setup, 23 December".

## Agreed with the user

1. Fix the upland's land height. **Done**, merged into multi-calib and develop.
2. Fix the forcing, with satellite melt dates as the check everywhere. **Factor worked out, not yet in the forcing step.**
3. Use one multiplier range for every setup. **To be tested**; test queued.
4. Rerun 16 and 16t for all setups, and fail a pick whose yearly minimum snow grows by more than 10% of snowfall over the calibration years. **Waits on 3.** Add the snow check only if it is still needed.
   **24 Dec: the user does not want the snow-growth pick rule; the forcing should be right instead.** Do not add it. Gulkana's top band still gains snow with the factor, so that is the forcing problem to solve.
5. Every new calibration uses a build with SUMMA entry -112 (sunlight on slopes) and the start files corrected 24 Dec (see HANDOFF_breakup.md). The queued range test has neither.

Rules and bounds must be identical for added-data and general setups and for every glacier. If added data seems to need something different, fix its forcing. Reservoir constants (searched everywhere), albedo rules and Gulkana's air cooling stay as they are.

## Waiting on Anvil (ssh `anv`)

| Job | What | Estimated start, seen 23 Dec |
|---|---|---|
| 22906912 | range test, round name `range1` | 28 Dec 20:10 |
| 22888231 | eval-r16 | 24 Dec 14:15 |
| 22888196, 22888197, 22888201 | Slate valley searches | 24 Dec 13:37 to 14:15 |

- **Do not run `sync.sh` on Anvil until 22888231 has finished**: it would push the new channel widths into cases that job evaluates.
- The other queued jobs (Salcha, ida12, oos12, grid_*) are not part of this work.

## Next steps

1. When 22906912 finishes, fetch each case: `scratch/2026-12-14/anvil/fetch.sh <case> range1`, for wolverine_added_10b, wolverine_general, gulkana_added_10b, gulkana_general.
2. Rerun the picks to September 2026 and compare them with round 16, seed 42:
   - flow in both periods: `scratch/2026-12-23/forcing/score.py <run folder>`
   - melt dates: `scratch/2026-12-22/season_truth/snow_truth.py <domain> <run folder>`
   - snow growth: `scratch/2026-12-23/snow_rule/ratio.py <label suffix>`
   - The test changes two things, the range and the land-height build. Compare against the earlier picks rerun with label `height2`, all done, not only the original round. The picks are wolverine_added_10b calibration_r16 (464), wolverine_general calibration_r15_noflow (392), gulkana_added_10b calibration_r16_s43 (261, 434) and gulkana_general calibration_r16 (461), so not all are round 16 seed 42.
3. If one range holds, put the factor in the forcing step for all eight setups, leaving glacier stake snowfall unchanged; use one range; rebuild the cases; rerun 16 and 16t. If it does not, show the user where it fails before changing anything. Slate's search waits (see open questions).
4. Then redo:
   - `glacier.tex`: numbers and figures, plus the factor, and the snow check if used
   - `glacier_forcing_runs.tex`: 16t tables (Lemon's rain limit is now 2) and figures, and the start and end HRU, GRU and reach maps with the tributary

## Ask the user

- After the new 16t: should the tributary stay in both Wolverine setups? It helps added data but not general. The user said on 23 Dec to decide after that run.

## Code

- `summa` multi-calib holds everything below, built, and matches the branch to rounding on Wolverine picks 464 and 1048. develop has the land-height commits only: it has no stream domain, so no `streamSnowWidth`.
- mizuRoute reads each reach's roughness and width: 2b976a06 on multi-calib, 2bcfd4ba on develop.
- `summa_bank`, branch `upland-height`, merged; keep the worktree until the range test is judged. Built locally and on Anvil (`~/models/summa_bank`):
  - 95edb688: upland snow over a narrow reach, parameter `streamSnowWidth` in m, 0 = off (this is `bank-snow`)
  - 48ac21de, 92c0abd7: upland keeps its own elevation, slope and aspect as ice changes, and through a start file
- Workflow `cases.yaml`: Wolverine stream width 11.5 m, Lemon 16 m; Lemon added-data rain limit 2; new cases wolverine_delta_trib, wolverine_general_trib, lemon_stream_trib, lemon_general_trib (`scratch/2026-12-23/tributary/build.sh`).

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

Water-balance factor: one multiplier on rain and upland snowfall that makes WY2006-15 flow volume match the gauge (`scratch/2026-12-23/forcing/water_factor.py`). It is fitted to 2006-15, so only later years test it. Recomputed 23 Dec from `height2` runs of every pick, all on merged multi-calib (`land_height/rest.sh`), and run as label `factor2` (`forcing/factor2_run.sh`). Flow NSE WY06-15 / after, nothing refitted:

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

Snow with the factor: only Gulkana's top band (2030 m, 2.4 km2) grows. Growth WY06-15 against snowfall, limit 10% (`snow_rule/bands.py`): Gulkana added 9% (261 at 1.4), 12% (434 at 1.45), 16-17% (both at 1.5); general 4%. The first two runs predate the start-file fix. The Gulkana added range in the range test, 1.16-1.81, reaches well past this.

Days the model melts out after the images, lowest to top band, without / with the factor: Wolverine added -1, -12, 21 / -1, -12, 20; Wolverine general 1, -19, -2 / 7, -14, 7; Gulkana added 261 -1, -10, 12 / 6, -3, never bare; Gulkana general 3, -2, 35 / 1, -5, 18. PRISM was tried as a common fix and gives Gulkana too little (1.1 m against about 2.1 m needed).

Water temperature RMSE, K, to September 2022 / after, without and with the factor: Wolverine added with the tributary 0.39 / 0.38 and 0.39 / 0.39; Wolverine general with it 0.69 / 0.85 and 0.61 / 0.79; Lemon added 1.01 / 0.86 and 1.05 / 0.89; Lemon general 0.96 / 0.78 and 1.08 / 0.91.

## Open questions

- **Lemon** is 0.9 to 1.5 K cold in June and July, worst on dry days. A wider channel is ruled out: 11 m in the lower 900 m, about 7 to 10 m above, on the 2017 image, against 16 m in the model (`scratch/2026-12-24/lemon_width/`).
- **Slate**'s ground thaws and its aquifer drains all winter. Starting it frozen does not fix winter flow. Find the cause before a new search.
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
- The top upland is 36 degrees steep and SUMMA has no snow sliding. Proposed, not approved: the common precipitation factor in the forcing, and sliding of snow from steep upland to the ice and land below, in every basin, water conserved.
