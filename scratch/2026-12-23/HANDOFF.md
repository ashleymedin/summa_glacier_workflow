# Handoff, 23 December 2026: one set of rules, forcing fix, snow-covered tributary

Repos under `/Users/amedin/Research/SummaSundials/`: `summa` (multi-calib), `summa_bank` (worktree), `summa_glacier_workflow` (main; paths below are relative to it).
Plan: Claude Doc project `91bb44e7-a1b3-420f-bdef-b786d0ff43f8`, section "One set of rules for every basin and setup, 23 December".

## Agreed with the user

1. Fix the upland's land height. **Done**, merged into multi-calib and develop.
2. Fix the forcing, with satellite melt dates as the check everywhere. **Factor worked out, not yet in the forcing step.**
3. Use one multiplier range for every setup. **To be tested**; test queued.
4. Rerun 16 and 16t for all setups, and fail a pick whose yearly minimum snow grows by more than 10% of snowfall over the calibration years. **Waits on 3.** Add the snow check only if it is still needed.

Rules and bounds must be identical for added-data and general setups and for every glacier. If added data seems to need something different, fix its forcing. Reservoir constants (searched everywhere), albedo rules and Gulkana's air cooling stay as they are.

## Waiting on Anvil (ssh `anv`)

| Job | What | Estimated start, seen 23 Dec |
|---|---|---|
| 22906912 | range test, round name `range1` | 28 Dec 20:30 |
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
   - The test changes two things, the range and the land-height build. Compare against the earlier picks rerun with label `height`, not only the original round. Use `height2` where there is one (wolverine_added_10b 464, gulkana_general 461): the `height` runs were made before the start-file fix, 92c0abd7, so rerun the others first, on `summa`. The picks are wolverine_added_10b calibration_r16 (464), wolverine_general calibration_r15_noflow (392), gulkana_added_10b calibration_r16_s43 (261, 434) and gulkana_general calibration_r16 (461), so not all are round 16 seed 42.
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

Water-balance factor: one multiplier on rain and upland snowfall that makes WY2006-15 flow volume match the gauge (`scratch/2026-12-23/forcing/water_factor.py`). It is fitted to 2006-15, so only later years test it. Most factors, and all the runs with the factor, predate the start-file fix; recompute them before the factor goes into the forcing.

| Basin | Factor, added | Factor, general | Added pick, flow NSE WY06-15 / after | With the factor |
|---|---|---|---|---|
| Wolverine | 1.60 (1.69 from `height2`) | 0.58 | 0.84 / 0.84 | 0.87 / 0.86 |
| Gulkana | 1.4-1.5 | 2.35 (2.39 from `height2`) | 0.87 / 0.72 | 0.86 / 0.77, no snow pile |
| Lemon | 1.56 | 1.66 | 0.67 / 0.62 | 0.76 / 0.73 |
| Slate | 1.3-1.4 | 1.4 | 0.39 / 0.42 | 0.25 / 0.39, worse |

With the factor, snow on the lower bands leaves within 2 days of the images at Wolverine and 7 at Gulkana. The top bands are still 29 and 61 days late, and Lemon's lowest band 63. PRISM was tried as a common fix and gives Gulkana too little (1.1 m against about 2.1 m needed).

## Open questions

- **Lemon** is 0.9 to 1.5 K cold in June and July, worst on dry days. Untested idea: the channel is wider than 16 m above the gauge; measure it on 1 m images.
- **Slate**'s ground thaws and its aquifer drains all winter. Starting it frozen does not fix winter flow. Find the cause before a new search.
- **Upper-band snow** still melts out late even with the factor.
- **Wolverine**'s modelled front timing.

## Working rules that caught us out

- No bug fixes in the papers: only method, calibration rules and data. The land-height sentence was removed from `glacier.tex` at the user's request.
- Never launch stage 2 or `--pin-trial`. Kill by PID only. Never push. No Claude attribution in commits.
- Wolverine before Gulkana everywhere.
- In `rerun_trials.py`, `--pin` is for searched parameters and `--set` for the rest. Local reruns use `SUMMA_DIR=.../summa`; examples are `forcing/factor_run.sh` and `tributary/run.sh`.
