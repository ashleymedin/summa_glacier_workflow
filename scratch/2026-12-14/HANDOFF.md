# Handoff, 14 Dec 2026 (round 15 stage 2, glacier_forcing_runs.tex)

## 1. Wolverine 2008 temperature spike (open)
- Figure `figs/wolverine_best.pdf` panel (e): stream temperature spikes to 24 C on 1-5 Oct 2008 (stage-2 trial 121, `wolverine_stream_delta`). Other episodes stay under 8 C.
- Not the lake or delta (wetland columns stay 273-274 K), not friction heat (about 100 W/m2, at most 0.7 K per pass).
- The warm water arrives as lateral inflow: `averageRoutedRunoffTemp` reaches 289 K on 3 Oct and 297 K on 4 Oct.
- It coincides with non-zero runoff debts (`basin__AreaWaterDebt`, `basin__AreaNrgDebt`) on 1-4 Oct. The energy debt per unit water is about 240 K, below freezing, because it is a net of positive and negative terms (`run_oneGRU.f90`, debt block near line 780).
- Tried: in the repay branch, repay at `max(eDebt/wDebt, rho*Cp*Tfreeze)` instead of `eDebt/wDebt`. UNCOMMITTED edit in `summa/build/source/engine/run_oneGRU.f90` (multi-calib), built into `summa/bin/summa_sundials_mizuroute_opt.exe`.
- Result: peak 23.9 -> 18.5 C, hours above 8 C 75 -> 55. Not enough; the mechanism is incomplete.
- Next: rerun trial 121 with `averageRoutedRunoffTemp`, the debts and `scalarStreamTemp` written out, on the fixed build, and check the leftover-heat rule ("at most 0.1 K a step") and what temperature the repaid runoff has. Do not commit until the spike is gone. The user said NO changelog entry for this fix.
- Scripts: `scratch/2026-12-14/spike_diag.sh`, `spike_diag2.sh`, `spike_diag3.sh` (debts, bvars), `spike_fix1.sh` (fixed build, `SUMMA_DIR=.../summa`). Outputs in `runs/wolverine_stream_delta/stage2_r15_rerun/sample_121_{diag,diag2,diag3,fix1}`.
- This code is stream code, multi-calib only (not on develop).
- After the fix: rerun stage 2 for every stream case that has debts, redo the stage-2 reruns and figures.

## 2. Wolverine panel (f) shape (open)
- Added case peaks late (about 2.4 C in Oct); general case is 0.5-1 K too cold Jun-Sep. Look after the spike is fixed.

## 3. Gulkana (not started)
- Panel (f): both cases warm to 1.5-2.4 C in mid-May while the gauge is 0 C until early June; summer 0.5 K too cold. Panel (e): general-case spikes up to 7 C in late summer.
- Likely the fan spring-snow problem (see memory notes on Gulkana fan and snow multipliers); round 15's higher snow multipliers made it worse. Round 12's general case had the May peak, added did not.

## 4. Background jobs and files
- `scratch/2026-12-12/wg_repin.sh`: Wolverine general stage 2 re-pinned at calibration_r15_nse:467 (old runs kept as `*_pin478`). Done flag `scratch/2026-12-12/wg_repin.done`.
- `scratch/2026-12-12/stream_figs/lemon_rerun.sh` (done flag `lemon_rerun.done` exists).
- `scratch/2026-12-12/figs_after.sh` was KILLED (it would have overwritten the relabelled figures). Wolverine's figure currently uses the pin-478 stage 2 for the general line; redraw it with `plot_setup_runs.py wolverine ... temp:wolverine_general_stream:stage2_r15_rerun:<sample>_r15:general` once the 467 re-pin finishes (rerun its best stage-2 sample with rerun_trials.py first).
- `glacier_forcing_runs.tex` still to do: Wolverine paragraph and caption, Lemon and Slate sections, `tab:streamparams` (Wolverine general, Lemon, Slate columns), `tab:lemonslateparams`, Slate figure (`plot_slate_runs.py` needs adapting), `tab:stage2ab` Wolverine general row after the 467 re-pin, bbLatflow results, old `\atlim` marks. Values in `scratch/2026-12-10/r15/PLAN.md`.
- Stage-2 pooling values sit at 0-2% of the range (red) for Gulkana, Wolverine general and both Lemon cases; the range may need a lower bound.
- User suggested freeing more or new parameters in stage 2; baseflow-freed variants are already run for all eight cases. Not decided.

## 5. Rules
- Never push; no Co-Authored-By; changelog entry with hash and date for code changes, except where the user says otherwise (not for the debt fix). Code first, then log. Comments one line.
- Never edit a running script; use bash scripts (zsh word-splitting); count finite rows in calibration.nc.

## 6. Added later on 14 Dec

### Did low-flow KGE in stage 1 help? (scratch/2026-12-14/autumn.py, calibration years WY2006-15, sim/gauge volume ratio by month, r12 vs r15)
| case | Oct | Nov | low-flow KGE | NSE |
|---|---|---|---|---|
| Wolverine added r12 -> r15 | 1.32 -> 0.80 | 2.01 -> 1.09 | -0.67 -> 0.72 | 0.80 -> 0.84 |
| Wolverine general | 1.69 -> 0.80 | 1.66 -> 0.67 | -1.85 -> 0.60 | 0.83 -> 0.83 |
| Lemon added (342 -> 396) | 1.86 -> 0.94 | 2.23 -> 1.27 | -3.00 -> -0.20 | 0.66 -> 0.66 |
| Lemon general (333 -> 358) | 0.97 -> 0.84 | 1.23 -> 0.90 | -0.35 -> 0.48 | 0.65 -> 0.68 |
- Yes: autumn excess is gone at Wolverine and Lemon with no loss of NSE; Wolverine general now overshoots low (Nov 0.67). Spring (May) volume is still 0.4-0.8 of the gauge in every case.
- Gulkana has no r12 rerun with evaluation output, so no comparison (r15: Oct 0.94/0.84, Nov 0.87/0.60, low-flow KGE 0.29/0.41).

### Slate (why it looks smoothed after the spring peak)
- Slate general's balanced pick (385, seed 43) has summer flow 2% of the gauge's (Jul-Oct), NSE 0.11, low-flow KGE -0.47; its shared rain multiplier is 0.25 (limit 0.2). Slate added is 0.5-0.7 of the gauge in Jul-Sep. Round 13's trial 131 had 0.8, round 12's trial 56 0.6-0.8.
- The front is a trade-off between discharge, autumn low flow and SWEML SWE; the best-discharge trials (NSE 0.53, rain multiplier about 1.4) are not the balanced pick. The pick rule (balanced over span-scaled objectives) gives a poor discharge at Slate. Candidates and an alternative pick (weight discharge, or pick on discharge + low flow with a SWE floor) are the next thing to try. Stage 2 has nothing to search at Slate, so re-picking only needs the rerun and the figure.
- Slate's temperature error (1.8-2.9 K, 1-4 K too warm Jun-Sep) follows from this near-zero summer flow.

### Lemon
- Stream runs about 1.5 K cold Jun-Oct against the gauge (4 C peak); pooling goes to 0.06-0.10 K (bottom of range). Discharge is poor in spring (May 0.64) and autumn low flow only 0.48 general, -0.20 added.

### Files changed today (not committed)
- workflow repo: plot_slate_runs.py (round-15 figure), scratch/2026-11-30/plot_lemon_runs.py (blue/orange, labels), plot_setup_runs.py (held-out label in (e)), tex edits in coldstream/streamtemp/glacier_forcing_runs.tex (backup .bak_r15b).
- summa repo (multi-calib): run_oneGRU.f90 debt repay edit, uncommitted, built in build/cmake_build_mizu (binary summa/bin).
- `scratch/2026-12-14/rerun_fixdebt.sh` reruns every stage-2 pick on that build (label fixdebt, folders `stage2_r15_rerun/sample_N_fixdebt`); done flag `rerun_fixdebt.done`. Wolverine general not included (waits on the 467 re-pin: `scratch/2026-12-12/wg_repin.done`).

### SWEML vs SNOTEL at Slate, and the SWE metric
- Over the 5,936 days both exist: correlation 0.91, but SWEML holds 1.8x the SNOTEL snow (annual maxima 148-349 vs 53-277 mm; Feb-Apr ratio 1.4). SNOTEL 958 Coldfoot is at 326 m, below nearly every HRU (352-1002 m); SWEML is the area-weighted mean of three 0.25 deg cells (random forest on in situ snow water) and covers the basin's higher ground. SNOTEL has two very low years (2007 max 64, 2021 max 53 mm) that SWEML does not.
- Round-15 fits (WY2006-15): added vs SNOTEL corr 0.96, sim/obs mean 0.72, sd ratio 0.71, mean peak 111 vs 158 mm; general vs SWEML corr 0.88, sim/obs 0.60, sd ratio 0.84, peak 167 vs 227 mm. Both underestimate the amount; the shape is fine.
- Metric: NSE and RMSE rank trials identically for one obs series. KGE adds a bias term, so a high-snow reference (SWEML) pushes snowfall up (general: snow multiplier 1.53) while discharge wants rain (general: rain 0.25) - plausible cause of the Slate general discharge failure, not tested. Options: score SWE by correlation or KGE without the bias term (timing and accumulation shape, not amount), or use SNOTEL for the general setup too. Test on Slate general: rerun the search or re-pick with a SWE correlation objective.

### Slate snow targets must be made comparable (user, 14 Dec) - TODO
- Added (SNOTEL 958, 326 m) and general (SWEML basin mean of 3 cells, 1.8x the snow) score different quantities. Plan:
  1. General: if SWEML is high because the cells cover higher ground, score the model against the HRUs that match the cells' elevations (not the basin mean), after checking the SWEML cells' elevation range (`data/external/SWEML`, `scratch/.../sweml_swe.py`).
  2. Added: SNOTEL is lower than almost every HRU (352-1002 m), so lapse the modelled snow to the station (temperature and precipitation lapse to 326 m, or add a station-elevation domain/HRU) instead of using the forest HRU.
  3. Then re-pick/re-run Slate (see the pick problem above) and decide the SWE metric (correlation or KGE without bias, see above).

### Figures 12 and 14 (Lemon setup and end) redone
- `figs/lemon_setup_streams.pdf` (Fig 12) panel (a) now draws the general setup's reaches (trial 113) and Thomas lakes; `plot_basin_setup.py` got `--reach-run-general`. `figs/lemon_end.pdf` (Fig 14) panel (a) now shows reaches and lakes (`plot_lemon_end.py` takes a 5th argument, the general stream run); trials 358/396, stage 2 113/73. Captions updated; the cases no longer have bed lakes, the old text and insets are gone. Round-12 copies are `*.r12.pdf`.

### Lemon general reaches given bed stems (14 Dec, in progress)
- Fig 14a's reaches stopped at the general setup's start-ice front: the general domain's nhd.gpkg had no `reach_bed_gru<k>` layers, so its paths were 1913, 2995, 4035 m and its stream case's reaches (grow: true) could not lengthen as the glaciers retreated. Wrote the stems (`add_stream_grus.write_bed_stems`, the layers are in data/domain_LemonCreek_general_grus/shapefiles/nhd.gpkg; copy before: /tmp/nhd_lemon_general_before.gpkg), paths now 4832, 4749, 11507 m, rebuilt `lemon_general_stream` (`build_cases.py cases.yaml lemon_general_stream`; text settings unchanged, backup of the old inputs in scratch/2026-12-14/lemon_general_before). Topology lengths are now 4043, 4749, 11507 m.
- Lemon general's stage 2 plain design is rerunning on the new geometry: `scratch/2026-12-14/lemon_general_s2.sh` (old folders kept as `stage2_r15*_shortpath`; done flag `lemon_general_s2.done`). Then: redraw Figs 10, 12, 14 with the new pick (the rerun is `stage2_r15_rerun/sample_<s>_r15`), update the Lemon general cells of tab:streamparams (trial, pooling), tab:stage2ab (the stage2_r15_flow design for Lemon general was NOT rerun on the new geometry; its row is the short-path one), the Lemon text, and rerun the fixdebt rerun for Lemon general (`rerun_fixdebt.sh`'s Lemon general job reads stage2_r15 sample 113, which no longer exists).
- Wolverine/Gulkana general domains already follow the added-data front and bed path; Slate has no glacier.

### Debt-repay fix on every stage-2 pick (reruns done; `sample_N_fixdebt` beside `sample_N_r15`)
| case | max reach T, r15 -> fixdebt | hours above 8 C | gauge-day RMSE |
|---|---|---|---|
| Wolverine added (121) | 23.9 -> 18.5 C | 75 -> 55 | 0.347 / 0.660 unchanged |
| Wolverine general (159) | 8.1 -> 7.7 | 2 -> 0 | 0.799 / 0.956 unchanged |
| Gulkana added (160) | 5.4 -> 5.4 | 0 | 0.673 unchanged |
| Gulkana general (140) | 7.2 -> 4.7 | 0 | 0.572 unchanged |
| Lemon added (73) | 13.3 -> 10.0 | 332 -> 226 | -/1.116 -> 1.117 |
| Slate (both) | 23.5 / 26.6 C, unchanged | many (the whole summer is warm) | unchanged |
- The fix trims the spikes (Wolverine added still 18.5 C, Lemon added 10 C) but changes no score: the spikes fall on days the gauge does not record. It is not the whole cause: find what else carries heat into the lateral inflow in early October 2008 (diag runs in `sample_121_diag{,2,3}`).
- Slate's reach temperatures exceed 23 C for months in both cases: tied to its near-zero summer flow (see Slate section).
- Lemon general's fixdebt rerun used the old (short-path) stage-2 folder, discard it; Wolverine general fixdebt is sample 159.

## 7. Round 16 (launched 14 Dec 14:47): stage 1 without flow_low, paper-1 cases only
- Why: Wolverine general without flow_low NSE 0.87 vs 0.83 (Sep-Nov 0.87 vs 0.77); Lemon/Slate fall misses are storm peaks the model never makes, not baseflow (`discharge_shape.py`/`.png`).
- `scratch/2026-12-14/r16/run.sh` (run.log, logs/): targets discharge (NSE) + mass, summa_r14, 32x15, seeds 42/43, two at a time; Wolverine general seed 42 = calibration_r15_noflow. Then post_merge into runs/logs/2026-12-14r16.
- Then glacier.tex: round-16 numbers, drop KGE and the flow_low description (added and general).
- Next after that: forcing check of the storms (Lemon autumn, Slate September); stage 2 needs more parameters (baseflow/flow_low there?); beginning/end-of-season stream temperature sources at low flow.
- Forcing check (`storm_forcing.py`), top-10 Aug-Nov gauge peaks WY2006-15, mm/d over the basin (USGS areas match the domains): Lemon gauge peak day = 1.34x the raw 3-day forcing rain (forcing storms too small, as the annual 2x runoff deficit), sim 0.2-0.4 of the peak; Slate gauge 0.31x the 3-day rain (rain is there, the model damps it, sim ~0.3 of the peak); Wolverine 0.38x, sim 0.3-0.7 of the peak, worst on cold storms (T 1-3 C: 2010-10-02 15 vs 52, 2011-09-07 36 vs 92), a rain/snow split question.

## 8. Peaks and inflow sources (14 Dec afternoon)
- Slate (`slate_split.py`): hillslope storm runoff is flashy (7-9 mm/d, 27-28 Aug 2015, gauge 11.4); the in-GRU gamma delay (routingGammaScale 1.78e5 x 2.43 = 5 d) flattens it to 3.4; mizuRoute adds nothing. NSE across trials falls with the snow multiplier (r -0.56/-0.73): the SWE targets push snow up, the spring peak overshoots, slow routing hides it.
- Lemon: rain x0.56/0.82, snow x2.5-2.8; sim/gauge Nov-Mar 1.1-2.1, Apr-May 0.5-0.64, Sep 0.64-0.71: winter precipitation runs off instead of storing; cutting rain is the only lever, so autumn storms vanish. tempCritPrecip is not searched.
- Picks' mean gamma delay: Wolverine 0.2-0.4 d, Gulkana 0.1, Lemon 0.1/1.4, Slate 5.0/3.2.
- Inflow sources (`inflow_diag.sh` reruns sample_*_inflow, `inflow_sources.py` -> inflow_sources.txt): mid-summer lateral inflow 0.3-0.5 C (glacier melt, glacier runoff ~ all surface runoff), reach warms 0.3-1 K, gauge needs 1.2-2 C (Lemon 4 C vs 2.4). Late season the aquifer sets it: Wolverine aquifer 1.9 C -> reach 2.0-2.3 in Oct (gauge 1.35); Lemon aquifer 2.3 C, reach 1.5-2.2 (gauge 3.3-3.5). Gulkana May: gauge 0 C (ice), reach 0.7-1.3 C at near-zero flow.
- Lemon general stage 2 on the bed-stem geometry (lemon_general_s2.sh) STOPPED 14 Dec by the user at ~44/160 trials; runs/lemon_general_stream/stage2_r15 is partial, the short-path ones are *_shortpath. Lemon waits on the rain/snow (tempCritPrecip) fix.

## 9. Anvil and short tests (14 Dec evening)
- Anvil set up, see `scratch/2026-12-14/anvil/README.md` (laptop can't calibrate after Fri 18 Dec morning).
- calibrate.py: `--add NAME=LO,HI`, `--bounds NAME=LO,HI` (f55c083), `SWE_METRIC` env (2e97c2c). SUMMA corr metric on branch corr-metric (38b78f5f, worktree ../summa_corr), not on multi-calib yet: changelog entry when it merges.
- Submitted: Slate added/general x {base, routing 1e3-5e4, SWE corr, both}; Lemon added/general x {base, +tempCritRain 272.16-274.16}. Compare each with its t16_base (no flow_low), NSE, monthly ratios, storm peaks (storm_forcing.py), SWE.
- Lemon winter excess is aquifer baseflow (0.7-1.5 mm/d Dec-Mar), not rain; Oct-Nov is snow in the model (12-17 mm/d, snow x2.5).
- Stage-2 baseflow freeing was already tested in r15 (stage2_r15_flow, <=0.07 K held-out): don't repeat; the late-season error is aquifer temperature. One-stage three-target search: proposed A/B on Wolverine added on Anvil, not started.

## 10. glacier.tex without KGE/flow_low (14 Dec evening)
- glacier.tex: discharge objective is NSE only; KGE equation, low-flow paragraph, low-flow clause in results and figure caption removed. Moved (with the Wolverine general A/B, NSE 0.87 vs 0.83) to glacier_forcing_runs.tex, new section "Discharge objectives".
- plot_setup_runs.py: low-flow KGE in the legend only with LOWFLOW=1 (left uncommitted: the file had other uncommitted edits already).
- Still to do when r16 lands: Table 4 + its comments, figs (wolverine_best, gulkana_best, glacier_end), values in text.

## 11. Handoff for 15 Dec (written 14 Dec night)
Plan doc section "Round 16, the Anvil tests and the one-stage A/B (14 Dec)" has the same, with the run table.

Running:
- Laptop: r16/run.sh (Gulkana added s42 ~22:00, s43 ~00:30; Gulkana general ~02:00/05:00; post_merge into runs/logs/2026-12-14r16 after, ~07-09 Tue). Log r16/run.log.
- Anvil (logs /anvil/scratch/x-avanb/summa_glacier_workflow/anvil/logs, *-JOBID.out in anvil/):
  slate-t16 22726823 (pending), lemon-t16 22726824 (running), ws-1stage 22728366 (pending; one-stage Wolverine added,
  DISCHARGE_METRIC=nse, --obs *_to2015.nc masks flow + stakes after WY2015, temperature WY2016-22).

To do, in order:
1. glacier.tex from round 16 picks (post_merge output): Table 4 (table4.py) + its two source comments (still say round 15),
   figs wolverine_best / gulkana_best / glacier_end (plot_setup_runs.py without LOWFLOW), numbers in Results (multiplier
   comments, NSE claims, red-limit TODO). Wolverine before Gulkana everywhere.
2. glacier_forcing_runs.tex: streamflow results — r15 vs r16 (with/without flow_low), discharge_shape.py seasonal NSE,
   storm_forcing.py peaks, Slate routing delay vs snow multiplier, Lemon storms falling as snow and winter aquifer excess.
3. Anvil Slate/Lemon tests: fetch (rsync back runs/<case>/t16_* and *_evaluation; write anvil/fetch.sh), compare each
   variant to t16_base (NSE cal/held, monthly sim/gauge, storm peaks, SWE, tempCritRain value). Write as Slate and Lemon
   without stream temperature or flow_low in glacier_forcing_runs.tex (Lemon Creek and Slate Creek section).
4. One-stage A/B: run stage 2 of round 16 on wolverine_stream_delta pinned to the r16 Wolverine added pick (same as r15
   stage2 but --pin-trial calibration_r16[_s43]:N); then compare with ws-1stage's pick (rerun_trials.py WY2006-26 for
   held-out hydrology, temperature WY2023-26).
5. If tempCritRain is identified at Lemon, decide on searching it everywhere; merge corr-metric (38b78f5f) with a changelog
   entry only if SWE-by-correlation is adopted.
Laptop out after Fri 18 Dec morning: anything long goes to Anvil (sync.sh first).

## 12. Runoff-debt fix and the temperature runs (14 Dec, 23:00)
SUMMA 92200850 (multi-calib) fixes the runoff debt (HANDOFF_debt_fix.md). Water is unchanged, so round 16, the Lemon and
Slate t16 tests and all stage-1 searches stand. Stream temperature changes (Wolverine added 121 gauge RMSE 0.634 -> 0.596).
- New build summa_r16t = summa_r14 (ca7ceb78) + the fix cherry-picked (fd82c699, branch r14-debtfix, worktree
  ~/Research/SummaSundials/summa_r16t), so it differs from summa_r14 only in the fix. Same on Anvil: ~/models/summa_r16t.
- ws-1stage resubmitted on summa_r16t: job 22731511 (22728366 cancelled before it started).
- Use summa_r16t for every temperature run from now on: round-16 stage 2 (SUMMA_DIR=$HOME/Research/SummaSundials/summa_r16t
  locally), and rerun the stage-2 picks shown in glacier_forcing_runs.tex (Figs with water temperature, the stage-2 A/B
  numbers) on it before quoting them.
