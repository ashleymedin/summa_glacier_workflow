**Superseded by `scratch/2026-12-04/r12/HANDOFF_r12.md` (4 Dec).**

# Rebuild after round 11: one SUMMA build, every case refreshed (3 Dec 2026)

Commit locally, never push, no Co-Authored-By. **Don't change a build or rebuild a case under a running search.** Start once
these have finished:
- round 11's seed 43;
- the precipMultip pair test (`scratch/2026-12-03/pm/run.sh`);
- the Lemon general searches (`lemon_general/run.sh`);
- the Lemon precipMultip searches (`lemon_pm/run.sh`).

Those all stay on the 01ed6791 code, so they compare with each other and with round 11.

## 1. Code: what the next build has to hold

| Worktree | Code | Used by |
|---|---|---|
| `summa_r11` | multi-calib 01ed6791 | round 11, `lemon_general_grus` |
| `summa_lemon` | 01ed6791 + precipMultip (`precip-multiplier`) | the `_pm` pair test, `lemon_grus_snow` |
| `summa` | multi-calib 897353c8, 23 commits past 01ed6791 | nothing calibrated yet |

Since 01ed6791, multi-calib has gained these changes. Entries marked "-" change results.
- **-100**: van Genuchten and thermal-conductivity memos.
- **-101**: surface runoff on soil thawed above frozen ground runs through the thawed layers. This applies on the glacier uplands
  every spring, not only at Slate.
- **Stream only:**
  - reach friction from the discharge that falls each part of the reach (8c425faa);
  - reach depth from the routed discharge profile (a1d59859);
  - stream columns solved only for a stream temperature;
  - `streamShadeFrac`, which defaults to 0 (no change) without a line.
- MODFLOW GWE messages.

So round 11 cannot be reproduced on current code.

Branches not in multi-calib that carry live work (the user decides which go in):
- **`precip-multiplier`** (+5): decided by the pair test. When merging, renumber its changelog entry from 101 to **102**, since
  multi-calib already has a -101.
- **`layer-params` (+9) and `layer-transmissivity` (+16)**, the Slate soil-layer work, 28 behind. Under test in the Slate
  handoffs; it decides Slate's soil.
- **`reach-ice`** (+1, 10 behind): reach ice held apart from the routed flow (`HANDOFF_reach_breakup.md`).
- **`lateral-inflow`** (+1, 545 behind, `wetlandLandFrac`) and **`young-recharge`** (+1, 559 behind): stale; merge or drop.
- `katabatic-fetch`: rejected on 13 Nov; leave it out.

Steps:
1. Merge the chosen branches into multi-calib, each with its changelog entry.
2. Make one worktree `summa_r12` at that commit and build it in `build/cmake_build_mizu`.
3. Regression on `summa_test_cases` `gulkana_wolverine`, then the propagate-to-tests checklist (summa_test_cases README).
4. Afterwards delete `summa_r11`, `summa_lemon` and the finished test worktrees (`summa_fric_lk`, `summa_reachice_base`,
   `summa_reachice_lk`, `summa_rain`), after checking that nothing still runs from them.

## 2. Workflow: make a rebuild actually refresh

`scratch/2026-12-03/rebuild/audit.py` compares each built case with its template, leaving out what `cases.yaml` sets.

- Every case's decisions now match its template.
- **13 cases still carry `gwTempWindow`**, from the removed `airTempGW` option.
- The reason: `build_cases.build_inputs` copies the template only when `summa_inputs` does not exist. A rebuild refreshes neither
  `modelDecisions.txt` nor `localParamInfo.txt`, so stale lines and hand edits survive every rebuild.

To do:
1. Make `build_inputs` start both files from the template on every build. The build steps (`set_param_line`, `local_params`,
   wetland and stream lines, `decisions:`) then write each case's own lines again.
   - The audit shows every case-specific decision is already in `cases.yaml`, so no decision changes.
   - Rebuild one case to a scratch `dest:` and diff it against the old case before relying on this.
2. Settle the case keys still pending in today's handoffs before the rebuild freezes them:
   - `permafrost: jorgenson` on the glacier stream cases (`HANDOFF_permafrost_mat.md`, waits on the pf reruns being accepted);
   - `stream_shade: maps` on all stream cases (`HANDOFF_stream_shade.md`);
   - the reach Manning n, a decision for all stream cases (`HANDOFF_mizuroute_hydraulics.md`);
   - Lemon's `reachOutletElev` (`HANDOFF_lemon_friction.md`, step 3);
   - Slate's wet-day forcing (`HANDOFF_slate_forcing.md`).
3. Rerun `audit.py`: every case should read `matches`, apart from the lines the build adds (wetland, stream, `precipMultip`).

## 3. Rebuild and rerun order

Stream cases take their parent's parameters, so parents go first.

1. **Paper 1:** `wolverine_general`, `wolverine_added_10b`, `gulkana_general`, `gulkana_added_10b`. Rebuild them (with
   `upland_precip: total` if the pair test adopted it), spin up, then round 12 on seeds 42 and 43, as in `r11/run.sh`.
2. **Lemon:** `lemon_general_grus` and `lemon_grus_snow`. Rebuild, spin up, then search.
3. **Glacier stream cases:**
   - Rebuild `wolverine_stream_delta`, `wolverine_general_stream`, `gulkana_stream`, `gulkana_general_stream` and
     `lemon_stream_grus` after their parents' round 12 trial is chosen.
   - Then rerun the pinned trial, and the stream stages (`HANDOFF_lemon_restart.md` step 4 for Lemon).
4. **Slate:** the `slate_stream_*` cases on the same build once `layer-params`/`layer-transmissivity` are decided. Delete the
   superseded Slate variants first (ask the user which).

Spin up again after every rebuild; the state files are not carried from the old build.

## Decisions for the user

1. Which unmerged branches go into the round-12 build (section 1).
2. Whether to adopt precipMultip, after the pair test.
3. The pending case keys (section 2, item 2).
