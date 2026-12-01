# Handoff: stream cases after the under-ice fix (1 Dec 2026, evening)

Read first: memory `project_under_ice_gwtemp.md`; the plan doc (Claude Doc 91bb44e7-a1b3-420f-bdef-b786d0ff43f8, Model changes
section); `streamtemp/glacier_forcing_runs.tex` Figs 2, 3, 9 and the paragraph "Under ice and snow the reach is at the freezing point".
The paper is in svn (~/Research/USask/Writeups/summa_sundials_svn/coldstream), not git.

## Where things stand

- SUMMA multi-calib 3441fd3a (changelog 8b9070dc): reach water above freezing gives its heat to the base of the ice or snow over
  it, h = 1622 U^0.8 / D^0.2 (Ashton 1986). The reaches now sit at 0 °C under ice and snow, as the gauges do in spring.
- Every stream case is on `gwTemp airTemp` (C_ATGW 0.5, window 7 d), in cases.yaml (5fe455a, 6a08dfc). `deepTherml bedrockLyrs`
  only conducts. With soilBase the groundwater melts the reach's snow from below and May runs warm.
- Choices made: Wolverine takes the lake and the delta, and Gulkana takes the fan.
- The snowfall tie is in calibrate.py and rerun_trials.py (`tie_open_water`, 958b6a2):
  - On raw forcing only, the wetland and reach domains take frozenPrecipMultip@upland. This makes the general Wolverine lake open.
  - Station-corrected cases keep 1.0.
- Reruns are labelled:
  - `*_ui`: untied. These are used in Figs 2, 3 and 9.
  - `*_uis`: the tie test.
  - `454_ui_snow`: general Wolverine, tied.

| run | stream RMSE (cal / held out), K |
|---|---|
| Wolverine 420 lake+delta `420_delta_ui` | 0.51 / 0.50 (was 0.59 / 0.66) |
| Gulkana 440 fan `440_fan_ui` | 0.41 (was 0.64) |
| general Wolverine 454 `454_ui_snow` | 0.74 / 1.06 (was 1.16 / 1.41) |

## Running

Stream search `runs/wolverine_stream_delta/stream_ui` (scratch/2026-12-01/stream_ui/run.sh, log runs/logs/2026-12-01/stream_ui):

- Trial 420 is pinned, untied. The free parameters are wetlandStorageK, wetlandPoolCooling, the frozen-water albedos @wetland and C_ATGW (0–1).
- It runs 12 × 8 on 3 ranks.
- At generation 4 of 8 its best stream RMSE is 0.44 K (calibration period).
- The third objective prints `************`. That is mass balance overflowing its print format, as it did in every earlier search; it does not matter.
- When it finishes:
  1. Read the front and the C_ATGW values.
  2. Rerun the chosen member on its held-out period.
  3. Put C_ATGW into the stream cases' basinParamInfo.txt if it is well constrained.

## To do (the user's points of 1 Dec evening)

1. **Figs 2f and 3f: too wide a range, and the wrong comparison.**
   - The y-range is too wide, and the panels still compare options that are now settled: no lake / lake / lake+delta on Wolverine; no fan / fan / fan with flow / soilBase / aquiferTemp on Gulkana.
   - Redraw them with the chosen setup only (Wolverine lake+delta, Gulkana fan) against the gauge, on a y-range fitted to those lines. The gauges run from about −0.1 to 2 °C; a fit-to-data range is fine.
   - Possibly add the C_ATGW search member once it exists.
   - Script: scratch/2026-12-01/under_ice/figs.sh, which calls plot_setup_runs.py; `temp:` specs give the lines. Check plot_setup_runs.py for where the temperature panel's limits come from; `ROOM` adds space at the top for the legend.
   - Move the option comparisons into the text. glacier_forcing_runs.tex already gives their numbers.
2. **Gulkana fan runs are on stale inputs.**
   - `440_fan_ui` (Figs 3, 9d) used `--inputs runs/gulkana_stream_fan/summa_inputs`. Its TBL files date from 16 Nov, so it lacks the short tundra.
   - Another session rebuilt `runs/gulkana_stream` itself at 15:09 (020ce68), with the fan built in: short tundra, wetlandMaxArea 40000, wetlandFlatArea 51400.
   - Rerun 440 straight from `runs/gulkana_stream` (no `--inputs`), untied, then redraw Figs 3 and 9.
   - Spin-up: `runs/gulkana_stream/spinup` was redone at 14:49 by that session.
3. **Check the tie result before the text leans on it.** `440_fan_uis` gave 0.58 K, with Jan–Apr ice of 2.78 m against 1.34 m and twice the snow. I attributed that to the tie, but its trialParams.nc shows the same frozenPrecipMultip as `440_fan_ui`. Confirm the tie really reached the run, by checking how rerun_trials passes the tied values. If the tie did not reach the run, the 0.58 K comes from something else, and the text and the 958b6a2 commit message are wrong.
4. **Growing reaches.**
   - The added-data cases (wolverine_stream_delta, 2100 m; gulkana_stream, 1200 m) have fixed reaches.
   - `grow: true` is only on wolverine_general_stream and lemon_stream_grus.
   - The user asked whether ours grow. Decide whether the added-data cases should grow too: retreat is slow on the added-data setup, but it is consistent to have both grow.
   - Fig 9 draws the NHD path from the recent ice front to the gauge. It does not draw the model's reach, so a growing reach never shows. Add the model reach at 2026: its length from output, drawn from the gauge back up the path, or the start-to-end extent.
5. **Fig 9d: the fan is hard to see.**
   - It is drawn, but only in the inset, as a 41 m amber strip (area / length along the path from 1200 m to the gauge). Part of it lies outside the basin line, because the gauge sits on the outlet.
   - Consider a wider line, or a marker on the main panel.
6. **Fig 9c has no fan.** Gulkana's general setup has no stream case (Gulkana is a test basin for paper 2). Either build `gulkana_general_stream` (raw forcing, so the tie applies) or say so in the caption. The caption already says it.
7. **Not done.**
   - summa_test_cases baselines with stream reaches change with 3441fd3a, and that has not been propagated.
   - Fig 7 is still on the old build.
   - Lemon stream inputs and spin-ups belong to the Lemon session. Slate is not on airTemp.

## Rules

- Commit locally, never push, no Co-Authored-By.
- Other sessions share this checkout: stage only your own files. `git status` shows their runs/slate_* and runs/wolverine_general_stream.
- Use caffeinate for unattended runs, and `OMPI_MCA_mpi_yield_when_idle=1`.
- Put Wolverine before Gulkana everywhere.
