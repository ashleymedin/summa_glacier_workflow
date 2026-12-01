# Handoff: stream cases, setup and end figures (1 Dec 2026, evening)

Read first: memory `project_under_ice_gwtemp.md`; the plan doc (Claude Doc 91bb44e7-a1b3-420f-bdef-b786d0ff43f8, Model changes
section); `streamtemp/glacier_forcing_runs.tex`, section "The proglacial zone". The paper is in svn
(~/Research/USask/Writeups/summa_sundials_svn/coldstream), not git.

## Decided

- **Physics:** reach water above freezing gives its heat to the ice or snow over it (SUMMA multi-calib 3441fd3a, Ashton). Every stream case is on `gwTemp airTemp` (C_ATGW 0.5, 7-day window). `deepTherml bedrockLyrs` only conducts.
- **Setups:** Wolverine takes the lake and its delta on both setups. Gulkana takes the fan on both setups.
- **Snowfall tie:** on raw forcing only, the wetland and reach take frozenPrecipMultip@upland (`tie_open_water`, 958b6a2). That it reached the tied Gulkana run is confirmed: snow on the reach doubled, so 0.41 → 0.58 K came from the tie.
- **Figure order:** the setup figure, then Wolverine best, then Gulkana best, then the end figure. The tex is already moved; with that order the setup figure is now Fig 6 and the end figure Fig 9.
- **Fig 2/3 panels e and f:** the chosen setup of each calibration only (added-data and general), coloured as panels a–d. Panel f covers only days of year the gauge holds in three years or more (all of 2006 on Gulkana). The other options' numbers stay in the text.

## New today: forefield.py (workflow 99f9f32)

How the general setup knows whether a basin gets a delta or a fan:

- **Ground:** beside the NHD path from the ice front to the gauge, the ground is Copernicus GLO-30 (2011–14). Where the setup's bed is lower (ice gone since the DEM was flown), it is the bed, filled to its sills with the path carved in at the DEM's heights.
- **Plain:** under 4°, bare (Sentinel-2 median NDVI under 0.2) and not ice in the scenes. Water standing on the path in most scenes is a lake.
- **Classification:** the lowest plain stretch off the lake, gaps of 100 m joined:
  - a lake just below it and 100 m or longer: **delta**;
  - no lake below and 300 m or longer: **fan**;
  - otherwise: **none**.
- **Wetted area:** unmixed from SWIR, then fitted against the gauge's flow as A² = A0² + sQ. A0 is wetlandMaxArea.
- **Outputs:** `data/domain_*/observations/forefield/forefield.json`, plus `forefield_path.csv` (each test every 10 m up the path) and `forefield.png`.
- **In a case:** `forefield: true` in cases.yaml makes build_cases (and the plots) take the reach as the path above the plain, growing from its head (`grow_from`, reach_dist `--start`), and the wetland's area, max_area and elevation from the json.

| domain | kind | plain stretch | A0 |
|---|---|---|---|
| Gulkana general | fan | lowest 1750 m | 40,500 m² |
| Gulkana added-data | fan | lowest 1750 m | 42,100 m² |
| Wolverine general | delta | 190 m | 0.046 km² of plain |
| Wolverine added-data | delta | 160 m | 0.0081 km² of plain |

- On Gulkana the old imagery fit on the USGS DEM gave A0 40,000 m². The fitted s is 5.3e8 against SUMMA's 2FK of 4.1e8.
- On Wolverine, Sentinel-2 shows a delta of 0.008–0.016 km².
- Only `gulkana_general_stream` uses this. `wolverine_general_stream` could take its delta the same way; it still has no delta.

## Runs

| run | case | stream RMSE (cal / held out) | status |
|---|---|---|---|
| `440_fan_setup` | gulkana_stream (rebuilt, short tundra) | 0.39 K | use for Fig 3, 9d |
| `465_fan_snow1` | gulkana_general_stream, untied (fan/reach multiplier 1.0) | 0.52 K | stand-in for Fig 3, 9c |
| `465_fan` | same, tied (multiplier 4.78) | — | **fails**, see below |
| `454_tundra` | wolverine_general_stream rebuilt on short tundra, tied | running (setup_fan/wolverine_general.sh) | for Fig 2, 9a |
| `420_delta_ui` | wolverine_stream_delta, old tundra | 0.51 / 0.50 | replace after the rebuild |

**The stream search `stream_ui`** runs on wolverine_stream_delta (trial 420 pinned; free: C_ATGW, wetlandPoolCooling, wetlandStorageK and the frozen-water albedos @wetland). It is at generation 7 of 8, best 0.434 K. When it finishes:
1. Read the front and the C_ATGW values.
2. Rebuild wolverine_stream_delta on the short tundra (the pasted tundra handoff; it also brings `flat_area: floor`), spin it up, and rerun 420 with the delta (label `delta_tundra`).
3. Rerun the search's chosen member on that rebuilt case too.

## Bug: SWE does not balance on Gulkana's general fan when tied

- **Symptom:** `gulkana_general_stream` trial 465 with the fan and reach at the upland's raw-forcing multiplier (4.78) fails on 2006-05-23 21:00 in HRU 1, dom_type 5 (the fan). The snowpack is 571 mm and loses 6.9 mm in an hour that no flux accounts for. Flooded snow (`floodSnowTotal`) is already subtracted, so it is something else: snow over a wetland with a flow-scaled area (wetlandMaxArea > 0), or the wetland's water melting the snow from below.
- **Reproduce:** `runs/gulkana_general_stream/calibration_s43_rerun/sample_465_fan/output/failed_trials/dds_s000001/rerun.sh`.
- **Until it is fixed:** the general Gulkana stand-in is the untied run, and the captions must say so.

## Figures to make after the reruns

- **Setup figure** (`basin_setup_streams.pdf`): `plot_basin_setup.py ... --streams --stations --reaches --wetlands wolverine:general:wolverine_general_stream wolverine:added:wolverine_stream_delta gulkana:general:gulkana_general_stream gulkana:added:gulkana_stream`. The caption is updated.
- **Figs 2/3:** scratch/2026-12-01/under_ice/figs.sh needs its `temp:` specs changed to the two chosen runs per basin, as in setup_fan.
- **Fig 9:** scratch/2026-12-01/end_lake/figs.sh needs gulkana general's fifth field (`runs/gulkana_general_stream/calibration_s43_rerun/sample_465_fan_snow1`) and the new runs. The fan now follows the setup's own path. Update the caption's Gulkana general sentence ("has no stream case").

## Not done

- summa_test_cases baselines with stream reaches change with 3441fd3a; not propagated.
- Fig 7 (lake area) is on the old build.
- The reach width (3.5 m) is still from the 1 m image on both Gulkana setups.

## Rules

- Commit locally, never push, no Co-Authored-By.
- Other sessions share this checkout (Lemon edits build_cases.py and cases.yaml): stage only your own hunks.
- Use caffeinate and `OMPI_MCA_mpi_yield_when_idle=1`.
- Put Wolverine before Gulkana everywhere.
