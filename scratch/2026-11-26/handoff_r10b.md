> **Final (30 Nov 2026):** round 10b is the adopted added-data setup and round 10 the final general setup for glacier.tex. The 10b forcing now lives in `data/domain_{Wolverine,Gulkana}`, and the `_10b` shadow domains are gone.

# Round 10b handoff (26 Nov 2026, 20:20)

Workflow repo `~/Research/SummaSundials/summa_glacier_workflow`, python `/Users/amedin/miniconda3/envs/glacier/bin/python`.
Commit locally, never push, no attribution lines. Lemon is handed off separately (`handoff_lemon.md`); leave it alone.

## What 10b is

- Cases `wolverine_added_10b` and `gulkana_added_10b`: round 10's added-data cases with **both** precipitation rises above the gauges dropped.
  - The rain rise (`rain_grad`, `rain_multiplier_above_gauges` in corrections.csv) is gone, and with it the rain on the ice.
  - The upland snow rise (`upland_snow_grad`) is gone too. The upland snowfall multiplier is flat by HRU again, searched over 0.2-5.
- Each case has its own shadow domain: `data/domain_{Wolverine,Gulkana}_10b` holds symlinks plus its own `station_corrected`, and
  `domains/{wolverine,gulkana}_10b.yaml` describes it. Built by `scratch/2026-11-26/r10b/prep.sh`.
  - Only the `rain_multiplier_above_gauges` row and `pptrate` differ from round 10.
  - Annual precipitation by HRU against round 10: Wolverine x1, 0.936, 0.893; Gulkana x1, 1, 0.896.
- The code is round 10's: `SUMMA_DIR=summa_r10` (9f34c049). `summa_adv` (fd892832) has the same physics.
- Round 10's own cases (`wolverine_added`, `gulkana_added`) keep the rises (cases.yaml commit 93c3fbf) and are untouched.
- Decision record: `scratch/2026-11-26/DECISIONS_precip_rise.md`. Lemon keeps both rises, so this is Wolverine and Gulkana only.

## State

- Driver: `scratch/2026-11-26/r10b/run.sh` (PID 39172), log `scratch/2026-11-26/r10b/run.log`, run logs in `runs/logs/2026-11-26r10b/`.
  - It runs seeds 42 (`calibration`) and 43 (`calibration_s43`), 32 x 15, 4 ranks each, and evaluates each one.
  - Done: both seed-42 calibrations with their evaluations, and Wolverine seed 43 with its evaluation.
  - Still running at 20:20: the evaluation of Gulkana seed 43.
- `scratch/2026-11-26/lemon_general/run.sh` (the Lemon session's) waits on PID 39172, so it starts as soon as the driver ends.
- **Not done:** post-processing (merged front, picks, reruns, glen factor, aligned runs, glacier change).
  - Round 10 used `scratch/2026-11-23/r8/post_merge.py <case> <logdir> calibration calibration_s43`, for example as the 10b command
    `post_merge.py wolverine_added_10b 2026-11-26r10b calibration calibration_s43`.
  - For 10b, its `VELOCITY` dict (imported from `post_cal`) has no `*_10b` keys, so it raises KeyError. Point them at the basin's
    `data/domain_<Basin>/observations/storage/velocity/itslive_annual.npz`.
  - It also re-runs `calibrate.py evaluate`, which run.sh has already done.
  - `compare_glacier_change.py` gets `domains/<basin>.yaml`, from `case.split("_")[0]`, which is fine (same glacier data).

## Seed 42 against round 10 seed 42 (from the evaluation.csv files)

The scores are KGE (maximise) and balance RMSE in mm (minimise); "cal" is the calibration years and "eval" the held-out years.

| | KGE cal | balance cal | KGE eval | balance eval |
|---|---|---|---|---|
| Wolverine r10 (best trials) | 0.905-0.907 | 462-479 | 0.86-0.89 | 304-400 |
| Wolverine 10b | 0.878-0.885 | 456-458 | 0.86-0.88 | 385-405 |
| Gulkana r10 best KGE (444) | 0.928 | 557 | 0.700 | 566 |
| Gulkana 10b best KGE (299) | 0.940 | 444 | 0.772 | 487 |
| Gulkana r10 balanced-ish (450) | 0.898 | 358 | 0.766 | 428 |
| Gulkana 10b balanced-ish (440) | 0.919 | 345 | 0.742 | 438 |

- Wolverine: the rises gain about 0.02 calibration KGE. Evaluation is about even, except round 10's discharge-leaning trials
  (353, 402, 466: eval balance about 305), which 10b doesn't reach.
- Gulkana: 10b dominates in calibration, and evaluation is mixed.
- So far, neither rise clearly earns its place; seed 43 and the merged picks decide.
- Round 10's merged picks: `runs/logs/2026-11-25r10/picks_*_added.txt`. Wolverine balanced 471 (0.905, 462), Gulkana balanced
  s43/454 (0.912, 389). Round 9's: `runs/logs/2026-11-24r9/picks_*`.
- Round 10's upland multipliers (balanced picks) rise by HRU: Wolverine 2.16-3.75, Gulkana 2.51-4.02. Round 9's were flat
  (2.21 and 2.89).
- 10b is not a physics-only comparison with round 9, because round 9 had the rain rise.

## If 10b is adopted

- Rebuild the stream cases from the 10b parents (`wolverine_stream_delta` takes its parameters from `wolverine_added`; also
  `gulkana_stream`).
- In `~/Research/USask/Writeups/summa_sundials_svn/glacier/glacier.tex`, take the rise out: eq. `uplandsnow`, the rain-rise sentence,
  the forcing-table entry, the 0.4-4 range and the two sentences plus the `% COULD CHANGE` comment near line 1173.
  - Otherwise, fill in the `% ROUND 10` values (2.18, 2.72, and the "middle of its range" sentences).
- Leave the user's own edits in glacier.tex alone.

## Don't

- Don't change the `wolverine_added` or `gulkana_added` entries, or their `summa_inputs`: round 10's results depend on them.
- Don't kill PID 39172 or the Lemon session's waiters.
- The other sessions' uncommitted files: leave them.
