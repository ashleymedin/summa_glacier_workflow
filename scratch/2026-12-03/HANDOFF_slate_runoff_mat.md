# Handoff: surface runoff on frozen ground leaves at the mat's temperature (3 Dec 2026)

For the coldstream paper ("Why the water warms too early" in `glacier_forcing_runs.tex`). Part of sorting out Slate's early-summer
rise; siblings are `HANDOFF_slate_june_water.md`, `HANDOFF_reach_friction.md`, `HANDOFF_mizuroute_hydraulics.md`,
`HANDOFF_reach_breakup.md`. Commit locally, never push, no Co-Authored-By.

## The problem

Slate's water is 3–5 K too warm in June–July every year, +1–3 K in August, about right in September and −1 K in May (trial 113,
`slate_stream_org_ir`, map shade, permafrost-map start; rerun label `pfshd`, budget rerun `pfbud` in
`runs/slate_stream_org_ir/mc_org_ir_rerun/sample_113_pfbud`). The reaches add most of it (see the siblings), but the hillslope water
is also handled oddly:

- In late June **surface runoff is 70–90% of the lateral inflow** (1.2–1.5 mm/d on the high tundra HRUs 3, 6, 9).
- SUMMA sends it to the channel at the rain's wet-bulb temperature, the canopy temperature for drip, and Tfreeze for melt
  (`summa_layerk/build/source/engine/run_oneGRU.f90` ~L622–632, `tempTop`). It never touches the soil.
- On a permafrost slope that water runs through the organic mat over the frost table. In late June the top soil layers are 13–16 °C,
  layers 3–4 are 4–7 °C and permafrost lies below, so the water should leave somewhere between, not at the rain temperature.
- The inflow is only ~0.5 K above the gauge (late June: inflow 8.3, gauge 7.8, outlet 11.9 °C), so this alone is worth ~0.5–1 K,
  but it is the inflow every reach starts from.

## To do

1. Decide what surface runoff on a soil-covered HRU exchanges heat with. Candidates:
   - the soil layer the infiltration-excess/saturation-excess water ponds on (the top layer), or
   - the layers above the frost table, weighted by liquid water (the mat's water column), or
   - the layer at the frost table (water perched on ice).
   Saturation-excess on a perched table is the Slate case; pick the one that conserves energy within the column (the heat must come
   out of the soil, not appear: see the "energy-conserving options only" rule).
2. If the water takes the layer's temperature, the column has to lose (or gain) that heat in the same step. Check how
   `basin__TotalRunoff` heat and the soil energy budget close today before changing `tempTop`.
3. Put it behind a decision or make it the only behaviour if it is backward compatible where there is no surface runoff (most
   glacier HRUs). Changelog entry (`-` prefix if it changes a BE solution).
4. Rerun trial 113 (`scratch/2026-12-03/stream_shade/rerun_budget.sh` as template, inputs `stream_shade/inputs_pf`) and score with
   `stream_shade/shade_scores.py` (LABELS env) and `slate_rise/rise.py`. Then the four glacier trials (420, 440, 454, 465) with
   `stream_shade/rerun_glacier.sh`.

## Build

`summa_layerk` (layer-transmissivity, has stream shade, 5f7e1154 + changelog), `build/cmake_build_mizu`,
`FC=/opt/local/bin/gfortran LIBRARY_LINKS='-llapack' make -j8`. Work on a branch off multi-calib in a worktree and merge it into
layer-params → layer-transmissivity, as stream-shade went in today.
