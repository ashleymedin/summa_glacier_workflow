# Handoff: stream cases, the forefield step, setup and end figures (1 Dec 2026, night)

Read first: memory `project_under_ice_gwtemp.md`; the plan doc (Claude Doc 91bb44e7-a1b3-420f-bdef-b786d0ff43f8, Model changes
section; **not yet updated with tonight's work**); `streamtemp/glacier_forcing_runs.tex`, section "The proglacial zone" (paragraph
"Which basins get a delta or a fan"). The paper is in svn (~/Research/USask/Writeups/summa_sundials_svn/coldstream), not git; it compiles
cleanly.

## Decided

- **Physics:** reach water above freezing gives its heat to the ice or snow over it (SUMMA multi-calib 3441fd3a, Ashton). Every stream case is on `gwTemp airTemp`, C_ATGW 0.5 with a 7-day window; `deepTherml bedrockLyrs` only conducts.
- **C_ATGW stays at 0.5 and the pool cooling at 0.** The stream search `stream_ui` found C_ATGW 0.62 with wetlandPoolCooling 2.3 K (calibration period 0.434 K). Rerun on the rebuilt case it gave 0.46 / 0.50 K, against 0.50 / 0.48 K at the defaults: it does not hold up on the held-out years.
- **Setups:** Wolverine takes the lake and its delta, Gulkana the fan, on both setups.
- **Snowfall tie:** on raw forcing only, the wetland and reach take frozenPrecipMultip@upland (`tie_open_water`, 958b6a2). That it reached the tied Gulkana run is confirmed: snow on the reach doubled.
- **Figure order:** setup figure, then Wolverine best, then Gulkana best, then the end figure (the setup figure is now Fig 6, the end figure still Fig 9).
- **Figs 2/3 panels e and f:** each calibration's chosen stream setup only, coloured as panels a–d. Panel f covers only days of year the gauge holds in three years or more. The other options' numbers are in the text.
- **Short mixed tundra** (the pasted tundra handoff): `wolverine_stream_delta` and `wolverine_general_stream` are rebuilt on it and spun up. Both Gulkana stream cases already were. Read_force, gwTemp and deepTherml were checked in all four.

## New tonight

- **`forefield.py`** (workflow 99f9f32): whether a basin gets a delta or a fan, from global data.
  - **Ground:** Copernicus GLO-30. Where lower, the setup's bed filled to its sills with the path carved in, as the ice has left it since the DEM was flown.
  - **Plain:** under 4°, bare (Sentinel-2 median NDVI under 0.2), and not ice in the scenes. Water standing on the path in most scenes is a lake.
  - **Classification:** the lowest plain stretch off the lake, gaps of 100 m joined. With a lake just below it and 100 m or longer it is a **delta**; with no lake below and 300 m or longer, a **fan**.
  - **A0:** fitted from the SWIR-unmixed wetted area against the gauge's flow, A² = A0² + sQ.
  - **Outputs:** `data/domain_*/observations/forefield/forefield.json`, plus `forefield_path.csv` (each test every 10 m up the path) and a png.
  - **Results:**
    - Gulkana: a fan on the lowest 1750 m, A0 40,500 m² on the general domain and 42,100 m² on the added-data one (the old imagery fit gave 40,000).
    - Wolverine: a delta of 160–190 m above the lake on both setups.
- **`forefield: true`** in cases.yaml: build_cases and the plots take the reach as the path above the plain, growing from its head (`grow_from`, reach_dist `--start`), and the wetland's area, max_area and elevation from the json.
- **`gulkana_general_stream`:** the general setup's Gulkana case, built that way. Its reach is 200 m, growing up the path; its fan is A0 40,500 m² with F 56,300 m² per m.
- **Setup figure:** `plot_basin_setup.py --wetlands` draws each stream case's lake basin or fan at the start.
- **Bug fix a026623:** build_cases failed on any wetland without `gru`. The Lemon session's code formatted `wetland['gru']` before testing for it.

## Runs in the figures (scratch/2026-12-01/setup_fan/figs.sh draws all four)

| figure line | run | stream RMSE (cal / held out) |
|---|---|---|
| Wolverine added, lake + delta | wolverine_stream_delta `420_delta_tundra` | 0.50 / 0.48 K |
| Wolverine general, lake | wolverine_general_stream `454_tundra` | 0.72 / 1.02 K |
| Gulkana added, fan | gulkana_stream `440_fan_setup` | 0.39 K |
| Gulkana general, fan | gulkana_general_stream `465_fan_snow1` (fan and reach snowfall 1.0) | 0.52 K |

End-of-run areas in Fig 9:
- Wolverine added-data: lake 0.031 km² and delta 0.018 km².
- Wolverine general: lake 0.029 km².
- Gulkana fans: 0.041 km² (added-data) and 0.048 km² (general).

## Open

1. **SWE does not balance on Gulkana's general fan when tied.**
   - Trial 465 with the fan at the upland's raw multiplier (4.78) fails on 2006-05-23 21:00 in HRU 1, dom_type 5 (the fan). The snowpack is 571 mm, and 6.9 mm leaves it in an hour with no flux to account for it.
   - Flooded snow (`floodSnowTotal`) is already subtracted, so the suspects are snow over a wetland whose area follows its flow (wetlandMaxArea > 0), or melt from below by the wetland's water.
   - Reproduce with `runs/gulkana_general_stream/calibration_s43_rerun/sample_465_fan/output/failed_trials/dds_s000001/rerun.sh`.
   - Until it is fixed, the general Gulkana fan runs at snowfall 1.0, and the Fig 3 and Fig 9 captions say so.
2. `wolverine_general_stream` has no delta; forefield finds one (0.046 km² of plain). Either add it with `forefield: true`-style keys for a delta, or say why not.
3. The reach width (3.5 m on Gulkana, 5 m on Wolverine) still comes from the 1 m image or a guess on both setups. It is the last non-general reach input.
4. Update the plan doc and the memory with tonight's work. The memory is partly done.
5. Not done:
   - summa_test_cases baselines with stream reaches (3441fd3a).
   - Fig 7 on the old build.
   - The text's option numbers for Wolverine and Gulkana are still from the old tundra: no lake 0.66 / 0.95; Gulkana soilBase 0.44, aquiferTemp 0.69.

## Rules

- Commit locally, never push, no Co-Authored-By.
- Other sessions share this checkout (Lemon edits build_cases.py and cases.yaml): stage only your own hunks.
- Use caffeinate and `OMPI_MCA_mpi_yield_when_idle=1`. Under zsh, run scripts with `$X`-style argument lists through bash.
- Put Wolverine before Gulkana everywhere.
