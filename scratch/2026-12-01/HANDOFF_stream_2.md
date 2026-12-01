# Handoff: stream cases, second night (1 Dec 2026, late)

Follows `HANDOFF_stream.md`. Read the plan doc's new section "Groundwater temperature: a choice or an assumption" (Model changes,
after the Workflow paragraph). The paper is `~/Research/USask/Writeups/summa_sundials_svn/coldstream/streamtemp/glacier_forcing_runs.tex`
(backup `.bak27` from before tonight). It compiles cleanly.

## Done

1. **Gulkana general fan SWE failure: not a bug in current SUMMA.**
   - The failing run used a binary built before 38c1bbbe (white-ice flood saved with the restore state).
   - multi-calib a53646c9 (just before that merge) reproduces the failure exactly: −6.9383403144 mm on 2006-05-23 21:00. The same commit with only 38c1bbbe cherry-picked runs through.
   - Clean builds of 119b3678 and 91dac5da run through too, with no wetland imbalance over 0.002 mm in 21 years.
   - No SUMMA change needed. The general fan now runs tied (4.78): `sample_465_fan_tied`, 0.51 K, the same as at 1.0.
2. **Wolverine general takes the delta** (workflow 6a44e72).
   - `forefield: true` with a `delta` now adds the delta above the lake: forefield.py's A0 14,800 m² at 419.5 m, opening with the ice.
   - Rerun `sample_454_delta`: stream RMSE 0.72 / 1.02 → **0.49 / 0.71 K**, with June to August 0.4–0.5 K warmer.
   - End of 2026: lake 0.030 km², delta 0.024 km².
3. **Reach growth on the added-data cases** (workflow 6b3dfbf).
   - `wolverine_stream_delta` and `gulkana_stream` were fixed reaches running under the start ice. They now have `grow: true`.
   - gulkana_stream also has `grow_from: 1362`, so its reach is the 1200 m above the fan.
   - Both were rebuilt from `scratch/2026-12-01/setup_fan/cases_grow.yaml`, cases.yaml without summa-35's `width_exp`/`ref_runoff` keys. **cases.yaml now has both grow and width**, so a rebuild from it turns the width on (summa-35's choice, commit 80546df). The decision is yours.
   - Reruns: `sample_420_delta_grow` 0.51 / 0.48 K in Fig 2 (all gauge days 0.49 → 0.50 K, April +0.16 °C) and `sample_440_fan_grow` 0.38 K (unchanged).
4. **Figures 2, 3, 6 and 9 redrawn** (`scratch/2026-12-01/setup_fan/figs.sh`; plot_basin_setup.py and plot_lake_end.py).
   - Yellow "recent front" rings are gone.
   - Fig 6 draws each case's reach at its run's start: Wolverine 648 m on both setups; Gulkana 194 m (general) and 1044 m (added) above the fan.
   - Fig 6 draws no lake or delta, since they start closed. The fans are in insets at their true width (~25 m), in the end figure's colour.
   - Fig 9 draws the reach at the end: Wolverine ~2030 m; Gulkana added 1187 m, general 194 m, where the model's debris-covered tongue still sits at the top of the general path.
   - Captions and the "Which basins get a delta or a fan" paragraph are updated: the Wolverine general delta, reach growth, the tied general fan, and the SUMMA hash 91dac5da.
5. **forefield.py is in glacier_forcing_runs.tex.** It's the paragraph "Which basins get a delta or a fan" in the proglacial-zone section. Its numbers are now updated for tonight.
6. **gwTemp: a choice or an assumption.** New plan-doc section. The proposal is to assume airTemp (C_ATGW 0.5, unsearched) on the glacier stream cases, report soilBase once as the energy-conserving cost, and keep the decision in SUMMA for MODFLOW and Slate. It's your call, and it's open whether C_ATGW should leave the stream search.

## Gulkana's June (why it "still looks pretty bad")

- July and August are close (July 1.15 vs 1.24 °C). June is 0.6 °C against the gauge's 1.29.
- Both fans stay at 0.01 °C until mid-June under snow and white ice. The water warms the day the ice goes.

| run | fan in late May | fan opens | June mean (gauge 1.29 °C) |
|---|---|---|---|
| added 440 (`fan_setup`) | 1.2 m white ice, then 2 mm SWE | 14 Jun | 0.63 |
| general 465 tied | 3.5 m white ice, 700 mm SWE | after 30 Jun | 0.36 |
| added 440, grounded-cover | 0.34 m white ice, 600 mm SWE | 18 Jun | 0.58 |
| general 465 tied, grounded-cover | 0.33 m white ice, 1650 mm SWE | after 30 Jun | 0.36 (RMSE 0.51 → 0.50 K) |

- The fan's water is 5–15 cm deep, so the flood rule (which assumes a floating cover) turns the winter's snow into a thick white-ice slab.
- **SUMMA branch `grounded-cover`** (worktree `summa_grounded`, d4d05938, **not merged, no changelog**): a wetland's snow floods only while its cover holds less water than the outlet depth (`wetlandSill`, factored out of coupled_em). On the added fan it caps the white ice, but the snow then sits on the fan until mid-June, so June does not improve. Wolverine 420 is unchanged (0.49 K).
- So the remaining June error is the fan's spring snowpack: 535 mm on 20 May on the added fan, at its multiplier of 1.0. The gauge shows open water from about 1 June. Candidates, none tried:
  - wind scour of a flat bare outwash plain;
  - the fan's snow on HRU 1's lowest-elevation lapse rate;
  - routing the meltwater over, not under, a grounded cover.
- Scripts: `scratch/2026-12-01/fan_june/` (diag_snow.sh, grounded.sh, grounded_general.sh). Scores use summa-35's `scratch/2026-12-02/width_basins/compare.py`.

## Open

1. Grounded-cover: merge or drop. It is more physical and neutral on scores (Gulkana 0.38 → 0.39 K added, 0.51 → 0.50 K general; Wolverine unchanged), but it does not fix June. I'd hold it until the fan's snow is dealt with.
2. The width keys in cases.yaml for the added-data stream cases: summa-35 found Wolverine worse (0.49 → 0.51 K, April 0.11 → 1.00 °C) and Gulkana better (0.38 → 0.34 K).
3. The text's option numbers (no lake 0.66 / 0.95; Gulkana soilBase 0.44, aquiferTemp 0.69) are still from before the tundra and growth reruns.
4. Fig 7 is on the old build.
5. summa_test_cases baselines with stream reaches.

## Rules

Commit locally, never push, no Co-Authored-By. summa-35 (the Lemon session) shares the checkout and was told about every file above.
