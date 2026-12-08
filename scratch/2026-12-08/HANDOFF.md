# Handoff, 8 Dec 2026 (night)

The plan doc has the same story with a to-do checklist: "Stream Wetland Temperature Plan", section "Update 8 December".

## Running or queued (all on summa_r12 unless noted)

| What | Where | State at 01:40 |
|---|---|---|
| Wolverine aquifer search `stream_r12aq` (pinned 457, aquifer freed) | `runs/wolverine_stream_delta/stream_r12aq` | search done; evaluation running |
| Lemon aquifer search `stream_r12aq` (pinned 342, imagery lake areas) | `scratch/2026-12-08/lemon_lakes/run.sh` | search running, evaluation follows |
| Gulkana aquifer search `stream_r12aq` (pinned 444, imagery fan) | `scratch/2026-12-08/gulkana_fan/run2.log` | waits for the Lemon evaluations to end |
| Lemon evaluations `calibration_pm`, general `calibration_r11` | `scratch/2026-12-07/relaunch`, `lemon_general_eval` | nearly done, only confirm scores |
| Overnight redraw | `scratch/2026-12-08/overnight/run.sh` | rebuilds wolverine_general_stream on its new forefield.json, reruns 443; after the Wolverine evaluation reruns trial 133; then every setup/end figure and wolverine_best / gulkana_best into `scratch/2026-12-07/setup_figs` and `wg_fig` |
| Upper-lake Landsat 2003-26 | `scratch/2026-12-07/lemon_lakes_2004/upper_landsat_all.csv` | running; so far 0.071 km2 in 2006 and 0.072-0.078 every year 2014-19 |

The redrawn figures are **not** copied into the paper yet: check them, then copy from `scratch/2026-12-07/setup_figs/*.pdf` and `wg_fig/{wolverine,gulkana}_best.pdf` to `streamtemp/figs/`.

## Done today

- **Wolverine aquifer**: balanced trial 133, KGE 0.909 (was 0.894), water RMSE 0.88 K (was 0.98); `aquiferBaseflowRate` stays near its floor (2.2e-8), exponent 1.3. Look at the winter bias in the rerun before calling it fixed.
- **Gulkana fan from the imagery on both setups**: `forefield: true` on gulkana_stream too, and `wetland: {flat_area: forefield}` = s / 2k (k = wetlandStorageK = 600 s), set a priori from the forefield fit of wetted area against flow (`forefield.apply`). Added-data fan July-Aug 0.044 -> 0.068-0.071 km2 (imagery 0.08-0.10); July/Aug bias -0.63/-0.53 -> -0.44/-0.35 K. General fan overshoots (0.14 km2) and runs +0.2/+0.4 K warm in Jul/Aug. Reruns: `runs/gulkana_stream/stream_r12_rerun/sample_76_fan`, `runs/gulkana_general_stream/calibration_r12_s43_rerun/sample_457_fan`.
  - forefield.py on gulkana_general fitted nothing (all gauge flows NaN in its csv though fetch_usgs works): its path is now the added-data one, so its forefield.json/csv were copied from data/domain_Gulkana. Worth a look.
- **General paths**: `terminus:` in domains/{wolverine,gulkana}_general.yaml = the added-data ArcticDEM front, nhd_reach.py rerun, so both setups follow NHD to the front (Fig 6c zigzag gone). Wolverine general forefield now finds a delta (1250 m up, A0 0.015 km2).
- **Lemon lakes fixed at imagery areas** (0.072, 0.053, 0.020 km2), case rebuilt and 342 rerun (`sample_342_lakes2`).
- **Figures**: lake/fan fills get a thin solid outline; fan drawn as a band along its whole stretch to the gauge; Fig 9 fills the observed footprints first; Fig 14 insets back without labels, no observed-lake outline (fixed lakes are drawn from that scene, and it has no water at the bed lakes); one-panel figures (Fig 15) have no letter; R labels borderless; before/after Landsat (Aug-Sep 2003-06 composite) vs Esri for Figs 5 and 13.
- **Slate GRUs**: split_grus.py folds detached pieces into their neighbour (2dbbf26). Still odd: G1 reaches the confluence through a thin staircase corridor along R1 (`scratch/2026-12-08/slate_grus/confluence.py` draws it). Not fixed.
- **Plan doc**: evaluation idea under Lake area; Update 8 December section with the to-do list.

## Your questions, answered in the plan

- *What lets a lake grow?* Only a basin mask: full area = ice-free part of the mask, capped by wetlandMaxArea. Lemon's three Thomas lakes have none (use_mask 0), so their full area is fixed; only stage below the outlet and spread above it move. Wolverine's, Ptarmigan's and the tongue lakes have masks because bed_lake.py finds a closed bed basin under the starting ice on the reach path.
- *Did the upper lake grow?* Landsat says no since 2006 (0.071 then, 0.072-0.078 in 2014-19); 2003 has one scene, read as no water (likely snow or ice cover). That conflicts with Sheik et al. 2015's 2012 delta, and they show Lemon Creek Glacier's outflow entering Lake Thomas, which the model routes past. Open: needs an imagery check of 2010-2014 routing.

## Not started

- Lemon general stream case + calibration + aquifer search.
- Slate GRU corridor fix, rebuild, re-search; general Slate search?
- General fan overshoot.
- Paper text for the fan and aquifer trials.

## Proglacial water rule (later the same night)

`scratch/2026-12-08/proglacial_rule/basins.py` lists every closed bed basin on each stream path with trust tests (`basins.csv`).
The Ptarmigan bed lake is an artifact: its ground is ice-free in 2025-26 with no water, and the 2021 survey puts it 20 m above
Millan's bed with no hollow. The Lemon tongue basin is still under ice in 2021, so it can't be checked. Wolverine's real lake is
invisible to its melt-out bed (the DEM sees the water surface). Revised rule in the plan ("What the beds say"): seen water is a
lake (footprint mask, Huggel depth); a bed basin is a lake only on a seen bed; Millan-only basins are future candidates, not
hindcast lakes. On it, Lemon drops the Ptarmigan and tongue lakes at the next rebuild (the running Lemon aquifer search still has them).
Not implemented yet: a script that writes each case's wetlands from the rule instead of cases.yaml choices.

## Overnight results (02:47)

- Overnight script finished: figures in `scratch/2026-12-07/setup_figs/` and `scratch/2026-12-07/wg_fig/{wolverine,gulkana}_best.pdf`,
  not yet copied to the paper. Wolverine figures use aquifer trial 133 (`stream_r12aq_rerun/sample_133_aq`) and the general rerun on the
  new forefield (`sample_443_ff`); Gulkana uses the fan runs.
- **The Wolverine aquifer search did not fix the winter**: 133 is +1.7 K April, +2.2 K November (83 was +1.6, +2.5). The reach takes
  groundwater from a ~1 m aquifer held at the bedrock's +1-2 C (SUMMA's aquiferRockHeat); the general trial's aquifer is empty and its
  reach freezes. The gauge has no winter flow, and the RMSE is mostly summer, so the search keeps the slow aquifer. Next: a shoulder-month
  temperature target or a winter-flow constraint, then search again. Plan updated.

## Afternoon, 8 Dec (14:30): two-stage calibration, repo tidied

Decided with the user: no more targets piling onto one search. **Stage 1** = discharge + one storage target (the paper-1
searches; Slate: `snotel_swe` added-data, `modis_sca` general). **Stage 2** = pinned on the stage-1 trial, stream + aquifer
parameters free, scored on **water temperature + `flow_low`** only (`flow_low` = the driver's `low_flow = 0.3` target, discharge
KGE on the lowest 30% of observed days, as in the Sagehen MODFLOW tests). Written in the plan: "Calibration in two stages
(decided 8 Dec)", with its own to-do list.

- Stage 2 frees aquiferBaseflowRate, aquiferBaseflowExp, wetlandPoolCooling, and wetlandMinDepth where the outlet depth is a
  range (Gulkana, Lemon; Wolverine's is fixed from the bed). wetlandStorageK (600 s) and albedoFrznWat{Visible,NearIR}@wetland
  (0.7, 0.5) stay fixed (runs/calibrate.py SEARCHES["stream"]): the fan's flat_area = s/2k is built with k = 600 s.
- The `temp_shoulder` target was dropped from calibrate.py before it ran (8cf7aea); its masked obs file deleted.
- No monitoring wells: USGS NWIS has no groundwater site in or near any of the four basins.

### Running / queued (summa_r12 unless noted)

| What | Script / log | State at 14:30 |
|---|---|---|
| Wolverine stage 2 `stream_r12lf` (pin 457) | `aquifer_shoulder.sh` → `aquifer_shoulder.log` | waits on the Lemon stream + added-data evaluations (~16:00), then search 16×10 and evaluate |
| Gulkana stage 2 `stream_r12lf` (pin 444) | `gulkana_fan/run3.sh` → `gulkana_fan/run3.log` | same wait, runs beside Wolverine |
| Lemon aquifer `stream_r12aq` evaluation (old targets, old bed lakes) | `lemon_lakes/run.log` | 64/87 at 13:48; superseded: redo as stage 2 after the rebuild |
| Lemon added-data `calibration_pm` evaluation | `runs/logs/2026-12-04pm/evaluate_calibration_pm.log` | 152/156 |
| Lemon general `calibration_r11_s43` evaluation (summa_r11) | `runs/logs/2026-12-03lg/evaluate_calibration_r11_s43.log` | 57/207, about a day left; nothing waits on it now |

Progress: count `'sample'` lines in the evaluate log against the front size (`pareto_front == 1` in
`<run>/output/*calibration.nc`), not the `sample_*_settings` folders, which appear only as samples start.

### Next
1. When `stream_r12lf` starts, check run.log shows both targets scoring.
2. When it ends: pick (`scratch/2026-12-07/lemon_fig/pick4.py`), rerun with the stream extras, monthly bias with
   `scratch/2026-12-07/wg_fig/temp_bias.py` vs 133 (+1.7 Apr, +2.2 Nov), and full-discharge KGE vs 457 / 444.
3. Lemon: rebuild `lemon_stream_grus` (bed lakes gone from cases.yaml), spin up, stage 2 on 342.
4. Slate: G1 corridor fix (`slate_grus/confluence.py`), rebuild, stage 1 on discharge + snotel_swe without stream params, then stage 2.
5. Lemon general stream case; paper text for the two stages; copy redrawn figures into the paper.

### Repo tidy (workflow)
Committed: case inputs as run (8817e3a; stream rebuilds, general stream, `*_pm`, Slate cases, cold states), general forefield
paths + forefield plots + Coldfoot SNOTEL download (18b0018), scratch figures/notes 25 Nov–7 Dec (7f54ea7).
Ignored: `runs/*/pin_*` and Lemon's `calibration_pm_s43` links, `scratch/**/inputs/`, `scratch/**/ready`, `scratch/**/*.bak`.
Deleted: finished 1 Dec scratch run copies (`lemon_lakes/build_test`, `regress`, `lemon_temp/regress_width`, ~180 MB),
`slate_extend/before`, two .bak files. Tree clean.

## 8 Dec, 14:45: stage 2 targets changed

- Wolverine `stream_r12lf` still queued (`aquifer_shoulder.sh`, unchanged). `flow_low` is now the lower half of 15 Sep - 30 Nov
  (`flow_low:` in cases.yaml, `spikes/autumn_flow.py`); discharge is no longer scored unless listed (0ff94fe).
- Gulkana `stream_r12lf` stopped before it started (`gulkana_fan/run3.sh` killed): its low-flow days would ask for more groundwater,
  and its temperature record ends 12 Aug 2006. See the plan, "Low flow for excess groundwater".

## 8 Dec, evening: wetlands from the proglacial rule

- `lake_extent.py` (99ba8df): each domain's lake mask from every Aug-Sep Landsat (2003-15) and Sentinel-2 (2016-26) scene, water
  in two or more summers; `proglacial_water.py` leaves out water on today's ice.
- `proglacial: true` in cases.yaml (e2c0cfa): `build_cases.py` fills the wetlands from `proglacial.json` (footprint area, Huggel
  depth, Copernicus surface, shape 1.0; footprint mask under the start ice). On Wolverine (both setups) and lemon_stream_grus.
  Wolverine's lake is now 43,500 m2 and 9.2 m deep on both setups (was 2.25 m added-data, 19.9 m general). Test builds pass.
- Not rebuilt in runs/: `stream_r12lf` runs on the old Wolverine lake. The Lemon rebuild (step 3 above) now takes the rule's lakes.
- `stream_r12lf` after 80 runs: flow_low stuck near -0.30 even at aquiferBaseflowRate 0.03-0.1, so the autumn excess is water
  volume, not aquifer timing; stage 1's precipMultip@upland (2.28) is the first suspect.

## 8 Dec, night: stream_r12lf stopped; autumn excess traced; Wolverine rebuilt on the rule's lake

- `stream_r12lf` stopped at 80/160 (flow_low flat near -0.30 at every aquiferBaseflowRate).
- Cause: on the low-flow half of 15 Sep - 30 Nov, 133's aquifer baseflow (1.09 Oct, 0.95 Nov m3/s) is more than the gauge's whole
  flow (0.70, 0.46). It is upland autumn rain, multiplied by 457's precipMultip@upland 2.28 under `upland_precip: total` (round 12).
  r11 466 (snow-only multiplier): 0.87 vs 0.68 gauge, baseflow 0.41; r12 457: 1.36, baseflow 0.97
  (`aquifer_heat/autumn_budget.py`, `aquifer_heat/autumn_r11_r12.py`). Needs a stage-1 decision from the user (plan, "Cause of the
  autumn excess"): snow-only upland multiplier, or rain and snow apart with rain near 1. Stage 2 waits on it. Decided: apart (round 13).
- `proglacial_rule/rebuild_wolverine.sh`: both Wolverine stream cases rebuilt on the rule's lake and spun up;
  `proglacial_rule/rerun_lake9.sh` then reruns 133 (`stream_r12aq_rerun/sample_133_lake9`) and 443
  (`calibration_r12_rerun/sample_443_lake9`) for the 9.2 m vs 2.25 m comparison; sediment not refitted yet.

## 8 Dec, late: round 13 running (stopped 9 Dec, see below)

- `scratch/2026-12-08/r13/run.sh` (3c8f997): upland_precip split on wolverine_added_10b, wolverine_general, gulkana_added_10b,
  gulkana_general, lemon_grus_snow, lemon_general_grus; seeds 42 (calibration_r13) and 43 (calibration_r13_s43), 32x15, two at a time,
  each evaluated; logs runs/logs/2026-12-08r13. Rain 0.8-1.25 (W, G added), 0.2-2 (raw ERA5 precip incl. Lemon added); snow ratio 0.2-5.
- Slate (slate_stream_org_pfwd) is on split in cases.yaml but not launched: G1 corridor fix and rebuild first.
- Pick rule: only front trials with autumn low flow within 1.5x the gauge (`aquifer_heat/autumn_parts.py RUN_DIR OBS`); the pinned
  Lemon split test (runs/lemon_grus_snow/split_test, trial 36) kept a 3.1x floor at KGE 0.768, so discharge alone does not stop it.
- lemon_general_grus calibration_r11_s43 evaluation stopped at 20:05 after 90 samples (not by this session); round 13 spun the case up on summa_r12.
- `proglacial_rule/rebuild_lemon.sh`: lemon_stream_grus rebuilt on the rule's lakes, spinning up.
- Depth reruns: 133_lake9 RMSE 0.685 K (2.25 m: 0.697); 443_lake9 0.697 K (Millan 19.9 m: 0.587), 0.1-0.2 K colder Jun-Nov.

## 9 Dec: round 13 restarted with rain and snow multipliers apart

- The 8 Dec launch searched precipMultip@upland (rain and snow) with frozenPrecipMultip@upland on top, so the snow was a ratio to the
  rain (effective snow 0.04-10). Stopped after ~100 trials per Wolverine case; outputs deleted.
- SUMMA multi-calib (dc3a600c) and develop (40833c3f): precipMultip is gone, replaced in its slot by `liquidPrecipMultip` (rain only,
  default 1); snow is times frozenPrecipMultip alone. Changelog entry 104 rewritten for it on both. SUMMA stops (err 40) on a
  localParamInfo line it does not know, so a case listing precipMultip needs summa_r12 or summa_r13p.
- summa_r13p (branch `liquid-precip`, round 12's 86766a64 + liquidPrecipMultip on top of precipMultip, changelog 108) is only round 13's
  binary: same solutions as multi-calib with precipMultip at 1. Do not merge it; delete branch and worktree after round 13.
- `split` searches liquidPrecipMultip@upland (rain bounds) and frozenPrecipMultip@upland (0.2-5) (6be928e); the split cases' precipMultip
  lines are removed (ea3dde4), so they run on new binaries too.
- `upland_precip: total` (the *_pm cases) and the stream cases still list precipMultip: summa_r12 only. Their pinned round-12 trials
  (443, 457, 133, 342) carry precipMultip@upland = x; on a new binary that is liquidPrecipMultip@upland = x and frozenPrecipMultip@upland =
  x times the trial's frozen value, and the precipMultip line comes out of localParamInfo. Not done in calibrate.py yet.
- `scratch/2026-12-09/r13/run.sh` on summa_r13p, same cases, seeds and sizes; logs runs/logs/2026-12-09r13.
