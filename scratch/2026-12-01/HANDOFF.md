# Handoff, 1 Dec 2026: stream cases (reach, groundwater temperature, lakes, fans)

Scores are on Wolverine trial 420 (wolverine_stream_delta/calibration_final) unless stated. "RMSE a / b" is stream temperature, calibration (to Sep 2022) / held out (from Oct 2022).

## SUMMA (multi-calib)

| Work | Where | State |
|---|---|---|
| Reach grows with the glacier retreat: `reachDist` grid attribute, stream area = HRU area x open fraction of the path | merged, d1f8cd44 | Old binaries stop on the unknown attribute. No changelog entry (not V3 work). |
| `gwTemp` decision (soilBase default / aquiferTemp / airTemp), split from `deepTherml` (none / bedrockLyrs) | merged, 9e1e6603 | The store recharges at the deepest wet soil layer; no young-water mixing. `bedrockLyrs` and `gwTemp airTemp` are refused with MODFLOW; `gwTemp aquiferTemp` = GWE owns the aquifer temperature. Trial 420 bit-identical. |
| `wetlandLandFrac`: a share of the GRU's land runoff goes through the head wetland | branch `lateral-inflow`, e286fed6, worktree `summa_reach` | **Not merged.** At 0 it is bit-identical to the delta run. It hurts: Apr–May +0.3 to +1.2 K warmer, summer unchanged. Keep at 0 or drop. |

`summa_reach/bin` holds the current binaries, which include everything above. `summa_r10` (used by the Lemon sessions) is untouched.

## Workflow (main)

- **gw-temp merged (2c4ca52).** Templates carry `!gwTemp soilBase` commented out, so old binaries still read them. `set_decisions` uncomments a line a case sets. `slate_stream_airgw` now uses `gwTemp: airTemp`, so it needs a new binary.
- **summa_test_cases:** decision notes migrated (f2fb177, 599a243, a791f7e).
- **`bed_lake.py`:** a basin that two GRU reaches cross is kept once, by the first GRU (08820e8).
  - Lemon: GRU 1 0.130 km², sill 559.8 m, 9.3 m deep; GRU 2 0.027 km², 841 m, 6.4 m; GRU 3 is the same lake as GRU 1.
  - Slate has no glacier grid, so no lake.
- **`valley_floor.py`, new (de3b60e).** `wetlandFlatArea` = valley-floor area gained per metre of height above the channel (0.5–2 m) beside reach stretches under 3% slope (Copernicus GLO-30 at 10 m). `flat_area: floor` in a wetland or delta spec makes build_cases compute it.

  | Domain | Value (m² per m) | Check |
  |---|---|---|
  | Wolverine | 9,100 | Lake and delta both at this value: RMSE 0.59 / 0.66 → 0.56 / 0.58 K; July −0.57 → −0.43, August −0.23 → −0.06 |
  | Gulkana | 51,400 | Sentinel-2 wetted-area fit gave 53,000; flow-scaled fan Jul–Aug 0.56 → 0.53 K, trial 440 |
  | Wolverine general | 11,900 | none yet |

- **Global lake sediment (user's choice: depth from the bed, sediment fitted to the imagery area series).**
  - `scratch/2026-12-01/sed_fit/sed_fit.py` is an offline fit from a no-sediment run; it matches SUMMA.
  - The depth and sediment are identifiable only as a product. Chosen: settling 1e-4 m/s (medium silt) with `wetlandSedConc` 1.13e-3 m³ deposit per m³ inflow (about 1.8 g/L).
  - At the bed's 19.9 m depth and 0.77 shape:

    | Run | Lake area RMSE (km²) | Stream RMSE (K) |
    |---|---|---|
    | Current lake (fetch) | 6.8e-3 | 0.60 / 0.76 |
    | Bed depth + global sediment (bed_fit) | 6.8e-3 | 0.53 / 0.75 |
    | Bed depth, no sediment (bed_nosed) | 19.2e-3 (lake too big) | 0.48 / 0.57 |

  - Set on `wolverine_general_stream` (aaa06cc).

## Cases changed in cases.yaml but not rebuilt

- **`wolverine_stream_delta`:** lake and delta take `flat_area: floor`. It still uses the 2.25 m box lake and the old sediment (7.5e-4, 1e-5). Moving it to the bed depth + global sediment is the next consistent step; test that together with the flat area before rebuilding.
- **`gulkana_stream`:** the fan is now flow-scaled (`max_area: 40000, flat_area: floor`).
- A test build of both to scratch was clean. Rebuilding resets `coldState.nc`, so run `spinup.py` afterwards.
- **`wolverine_general_stream`:** rebuilt with the global sediment and flat area 11,900. Its spinup was lost in the rebuild, so run `spinup.py` again.

## Open

1. **The general Wolverine lake is stuck at 0.021 km² from 2013**, while the bed basin is fully free of ice by about 2017. Its snowpack never melts out:
   - a 2–4 mm residual remains every summer, and the peak grows to 1.9 m w.e. by 2025, more than the glacier domain beside it;
   - SUMMA skips the area update while `scalarSWE > 0`, so the lake never grows and the water stays at 273.2 K;
   - the added-data lake at the same 19.9 m melts out 140–250 days a year.

   Suspect lake ice or snow-ice being counted in its SWE. Look at the lake's SWE terms in the general run (`runs/wolverine_general_stream/calibration_s43_rerun/sample_454_nosed`), which used the earlier sediment. Its stream temperature is 1.16 / 1.39 K, 1–1.7 K cold in Jun–Sep (trial 454 has no stream fit).
2. **General-setup delta:** its low-flow area A0 has no imagery-free rule yet. The DEM cannot resolve the threads; the floor below 0.25 m is 118–155e3 m², too big.
3. **Lemon lakes from the bed:** not put in `lemon_stream_grus`. That case still uses the fixed 0.15 km² lake chain, and other sessions are running Lemon.
4. **Stale decision files on rebuild.** build_cases copies the template only into a new `summa_inputs`, so a rebuild keeps the old modelDecisions.txt. `wolverine_general_stream` was fixed by hand to readFullSeries and the gwTemp notes. `slate_stream_canopy`, `slate_stream_lat` and `slate_stream_lat_none` (untracked, another session's) are still on readPerStep.
5. **Live stream cases:** set `grow: true` on them once their binaries carry `reachDist`.

## Scripts (scratch/2026-12-01)

| Script | What it does |
|---|---|
| `general_stream/run.sh`, `score.py` | general stream case on trial 454 (bed, nosed) |
| `flat_area/run.sh` | delta + valley floor on trial 420 |
| `sed_fit/run.sh`, `sed_fit.py` | bed-depth lake on trial 420, no sediment or fitted (`run.sh CONC SETTLE`) |
| `../2026-11-30/lateral/run.sh` | `wetlandLandFrac` tests |
