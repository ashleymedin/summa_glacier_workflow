# Handoff, 3 Dec 2026 (night): conserving SUMMA is merged; calibrations can restart

Nothing is pushed.

## SUMMA multi-calib (01ed6791, built in `summa/build/cmake_build_mizu`)

| Commit | What it does |
|---|---|
| cfb3692d | (other session) The stream domain's first-step runoff of about −11 m/s is gone: it adds no runoff before its first network pass. |
| ab0a96f5 | **Bucket heat in the rock.** After each step the bucket and the top bedrock layer (the deepest soil layer without bedrock) come to one temperature. The heat moves exactly, and the water stays liquid. |
| a08a7fa1 | **Snow on an open stream** melts at once with the heat of the whole liquid column and joins the reach. A cover forms only once the column is at 0 °C. |
| 314ab5a2 | **MODFLOW seepage into the soil** (`modLatflow`/`modflowCpl`, `localColumn`) needs `gwTemp = aquiferTemp` and a GWE model. It arrives at GWE's temperature, not floored at 0 °C. |
| 47d780c7 | **Area changes conserve water and heat.** <ul><li>Snow, soil, canopy and bucket water, and the bucket's heat, move with the area through the upland.</li><li>Ground the ice leaves starts saturated at 0 °C; ground the ice covers gives up its soil water.</li><li>The difference is owed by the runoff through new restart variables `basin__AreaWaterDebt` and `basin__AreaNrgDebt`, repaid from at most half of each step's runoff.</li><li>The old negative-runoff clamp now books its deficit to the same debt.</li></ul> |
| 954d556a, 25554d61 | The merges. |
| b51877ed, 01ed6791 | Changelog: entry 69 items 3 and 7, one new line in entry 68, one in entry 57. |

Rules from 4b7e6a3b (earlier today) still hold:
- With no stream domains, no aquifer temperature is computed.
- Stream domains need GWE under MODFLOW.

The two MODFLOW drivers' edits (summa_modflow6*.f90) are still not compiled anywhere on this machine.

## SUMMA develop (b2da9bb4)

The area change is ported (1173fd20): water only, because develop's runoff carries no heat and has no aquifer temperature.
- There is no `basin__AreaNrgDebt`, and no negative-runoff clamp to replace.
- `gulkana_wolverine` in summa_test_cases matches develop until the glacier update at 00:00 on 1 Oct 2009; SWE first differs one output step before that midnight.
- Routed runoff over the run changes by 3×10⁻⁵ m.

## Results

Four stream trials, each spun up again; scripts in `rock_bucket/`:

| Trial | Daily RMSE (K), base / rock / rock+melt | Spring jumps over 1 K |
|---|---|---|
| Wolverine added (420) | 0.604 / 0.589 / 0.585 | 9 / 9 / 9 |
| Wolverine general (454) | 0.649 / 0.595 / 0.594 | 12 / 7 / 8 |
| Gulkana added (440) | 0.906 / 0.455 / 0.455 | 3 / 1 / 1 |
| Gulkana general (465) | 0.682 / 0.670 / 0.668 | 2 / 2 / 2 |

- **Rock:** Gulkana added's May falls from 1.55 to 0.19 °C (gauge 0.00).
- **Melt:** changes RMSE by 0.004 K or less. The spring jumps are still there; the cause is still open (see below).
- **Area conservation (`area_conserve/`):**
  - Round-10 general objectives barely move: Wolverine 454 0.8535 / 412.55 → 0.8538 / 412.53; Gulkana 465 0.8041 / 498.56 → 0.8044 / 498.60.
  - Gulkana general stream (465) runs through with no clamp.
  - Each yearly glacier update owes 0.02–0.5 Mm³ (saturated new ground), repaid within days.

## Cases (workflow ecab47f, 6f6b53c)

- **All four paper-1 cases are rebuilt** (`wolverine_general`, `wolverine_added_10b`, `gulkana_general`, `gulkana_added_10b`).
  - They still had the 2.0/0.2 m tundra from before 2f5163f. Round 10 was calibrated on it, so a rerun sees the 0.5/0.05 m tundra as well as the area conservation.
  - The Wolverine cases also still said `hyporhTdyn proxy`, which current SUMMA rejects at start-up. Now `bedStore`, which has no effect without streams.
- **`build_cases.py` copies the template's modelDecisions.txt only when a case has no summa_inputs.** A rebuild keeps the old file and changes only the decisions listed in `cases.yaml`. Twelve Lemon and Slate cases still say `proxy`:
  - Lemon: `lemon_general`, `lemon_added`, `lemon_grus`, `lemon_general_grus`, `lemon_grus_snow`;
  - Slate: `slate_stream`, `_lat`, `_none`, `_lat_none`, `_canopy`, `_short`, `_airgw`.

  Either fix those lines by hand, or make build_cases refresh the decision file from the template (safe only if every case-specific choice is in `cases.yaml`).

## Restarting calibrations

- **Glacier paper round 10:** ready on multi-calib 01ed6791 with the rebuilt cases.
- **Lemon and Slate:** rebuild on 01ed6791 or later, set any `proxy` to `bedStore` (or `none`), spin up again (the bucket's temperature and the debts are new state), then restart.
  - Lemon's worktree `summa_lemon` has multi-calib merged in (branch `precip-multiplier`, 4f3e03bc). Slate's `summa_slate`/`summa_layerk` still need it.

Paste into the Lemon and Slate sessions:

> Read `summa_glacier_workflow/scratch/2026-12-03/HANDOFF.md`. SUMMA multi-calib 01ed6791 merges the bucket heat in the rock, open-stream snow melt, seepage needing GWE, and area changes that conserve water and heat through a runoff debt. Merge it into your worktree, fix any `hyporhTdyn proxy` left in your built cases (a rebuild does not), rebuild, spin up again, then restart. Commit locally, never push.

## Lemon

Restart steps, worktrees, reference scores and cleanup are in `HANDOFF_lemon_restart.md`. Do steps 1, 3, 4 and 5 there. Step 2 (reading the old search) is done below.

- **`calibration_rain` stopped 3 Dec.**
  - It ran on the pre-conservation build (`summa_rain` 30405030). Seed 42 finished 259 of 480 trials (generation 8 of 15) with no failures; seed 43 never started.
  - The output stays in `runs/lemon_grus_snow/calibration_rain` as a guide. Don't rerun from it.
- **What it found (targets: discharge KGE, WGMS 01506 and 01105 RMSE, mass balance RMSE).** Discharge and the glaciers want opposite precipitation:

  | Best on | Q KGE | rain | upland snow | glacier snow GRU1 / GRU2 |
  |---|---|---|---|---|
  | discharge (trial 231) | 0.804 | 2.0 | 1.27 | 0.59 / 0.54 |
  | mass balance (trial 180) | 0.46 | 0.80 | 1.25 | — |

  - The best WGMS 01506 trials also have rain at 0.8.
  - Discharge's best trials give WGMS RMSEs about 5× worse.
  - Upland snow settles near 1.25 either way (population range 1.22–1.39), inside the 0.8–1.6 bound.
  - Rain does not settle: the population spans 0.79–2.42.
  - So no rain and snow split fits both: the gauge wants more water than the glaciers' balance allows.
  - Look at this again on the conserving build before setting the rain bounds. Area conservation and the rock-coupled bucket move water and heat between years, which the old build did not do.
- **`lemon_grus_snow` decision file still says `hyporhTdyn proxy`** (see Cases above). Fix it before the rebuild.
- **`summa_lemon`** is now branch `precip-multiplier` with multi-calib 01ed6791 merged in (4f3e03bc) and precipMultip (df1e5ac9, entry 101); see `HANDOFF_precip_multiplier.md`.

## Still open

- **Spring spikes:** 7–9 jumps over 1 K on Wolverine against none at the gauge. They follow reach cover appearing and going (2 Dec). The next thing to look at is how the cover breaks up (`lakeIceMinThick`, snow on a thin cover).
- **Glacier paper:** glacier.tex has a short paragraph on area conservation, after the debris re-split paragraph.
- **Stream paper:** streamtemp.tex has the bucket-in-rock text with the RMSEs and the open-water melt text.
- **MODFLOW paper:** modflow.tex has the seepage-needs-GWE note.
- **Backups:** `.bak_area`, `.bak_rock` and `.bak_seepgwe`.
