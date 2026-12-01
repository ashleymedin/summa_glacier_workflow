# Handoff, 1 Dec 2026 (afternoon): short tundra default, Slate setups, Slate water temperature

Write-up: `glacier_forcing_runs.tex`, Slate Creek section (from "The snow melted out three weeks late"), Fig `slate_best`. Record: `scratch/2026-11-26/slate/NOTES.md`, last section.

## Decided (user, 1 Dec)

1. **Mixed tundra 0.5/0.05 m with the forcing at 2.0 m is the default; the canopy radiation stays Beer's law.**
   - `canopySrad noah_mp` was rejected: Noah-MP's `radiation` also sets the snow and glacier-ice albedo, so `albedoMax` and `albedoDecayRate` stop acting.
   - With `noah_mp`, Wolverine general 454 falls from KGE 0.853 to 0.785, and its WGMS RMSE rises from 413 to 669 mm.
   - The short tundra alone moves the paper-1 KGEs by 0.012 or less and leaves the balances unchanged.
2. **Propagation**:

   | Where | Commit |
   |---|---|
   | Workflow template, all domain settings, `tests/` | `set_default.py`, 2f5163f |
   | summa multi-calib test case | a53646c9 |
   | summa develop test case | 77250ab4 (local, not pushed) |
   | summa_test_cases | bad3d2f |
   | `gulkana_stream`, rebuilt and spun up (it also picked up the flow-scaled fan) | 020ce68 |

   `build_cases` now:
   - refreshes the TBL tables from the template on a rebuild (30adb14);
   - sets the forcing height whenever `canopy_height` is given.
3. **Paper 1 stays at 2.0 m.** `glacier.tex` is unchanged; `coldstream.tex` Setup notes the difference.
4. **Slate setups.** Added-data scores SNOTEL SWE; general scores MODIS snow cover. Both also score discharge and water temperature.

## Still to rebuild on the short tundra (each needs `spinup.py` afterwards)

- `wolverine_stream_delta`: another session was calibrating and rerunning it (stream search pinned at 420).
- `wolverine_general_stream`: another session had just spun it up; its lake is under study (HANDOFF.md, open item 1).
- `lemon_stream`, `lemon_stream_grus`: Lemon sessions are active.
- Older Slate cases (`slate_stream`, `_none`, `_airgw`, `_lat`, `_lat_none`): superseded by `slate_stream_short`, so not worth rebuilding.
- `slate_stream_canopy` stays as the record of the `noah_mp` test.

## Slate (`slate_stream_short`, SUMMA 8b9070dc in worktree `summa_slate`)

Searches are 12 × 8, seed 42. Balanced trials come from `slate_setups/pick.py`, which leaves out trials with negative KGE. Scores are calibration / held out.

| | Added-data `mc_added`, trial 35 | General `mc_general`, trial 88 |
|---|---|---|
| Discharge KGE | 0.53 / 0.34 | 0.60 / 0.35 |
| Water temperature RMSE (K) | 2.61 / 2.76 | 2.84 / 2.87 |
| Snow score | SNOTEL KGE 0.69 / 0.80 | MODIS RMSE 0.16 / 0.16 |
| Upland snow multiplier | 1.40 | 1.35 |
| Melt-out after MODIS | 15 d | 13 d |

Trials at ×1.5 snow or more fit SNOTEL best (KGE up to 0.87), but their discharge KGE is 0.47 at most.

## Water temperature: two lines started (trial 35)

1. **Summer water** (`slate_water/`, `budget.py`):
   - The forcing is not short: HRU 7 gets more than SNOTEL every month.
   - June–September ET equals the rain, and most of it is intercepted rain evaporated from the canopy: 1.5–2.6 of about 3.2 mm/d in July. ERA5 rains on 84% of July days, the gauge on 32%.
   - `refInterceptCapRain` 0.2, against 1.0: ET falls from 281 to 243 mm/yr, July flow rises from 2.6 to 3.5 m³/s, RMSE improves from 2.66 to 2.42 K.
   - August stays at 0.3 against 2.7 m³/s. About 240 mm of ground ice thaws each summer but never drains.
   - No effect: `minStomatalResistance`, `throughfallScaleRain`, `f_impede`. `rootingDepth` 0.5 only shifts May's flow into June.
   - **Next:**
     - Put `refInterceptCapRain` in the search, or fix it from the literature.
     - Decide whether to correct ERA5's drizzle in the forcing (rain frequency).
     - Find a slow August store, such as an organic layer or a supra-permafrost store that drains for weeks.
2. **Stream shade** (`slate_shade/`):
   - SUMMA branch `stream-shade`, a700ac5c, worktree `summa_shade`, not merged, no changelog entry (post-V3 stream code).
   - It adds `streamShadeFrac`: that share of the stream's sky is hidden, its sun blocked and replaced by longwave at the air temperature.
   - Bit for bit at 0.
   - RMSE 2.66 K at shade 0, 2.24 at 0.3, 2.00 at 0.5, 1.80 at 0.7.
   - With shade 0.5 and `refInterceptCapRain` 0.2: 1.78 K.
   - At 0.7 June runs 0.5 K cold and August is still 1.2 K warm.
   - **Next:**
     - Get a shade value from data (riparian canopy along the NHD reaches, valley sky view from the DEM) rather than calibrating it, then merge.
     - The parameter is in no template yet; `slate_shade/make_inputs.py` adds it to a copy of the inputs.

## Other open items

- May runs 1.0 K cold against 0.3 before. Likely `under-ice` (3441fd3a), possibly `gwTemp`.
- Forest HRU 7 is still shaded (MODIS class 1 LAI 4–5), and it holds about 70% of SNOTEL's peak SWE.
- Spring air is 0.5–1.5 K colder than SNOTEL.
- The full Slate record still waits on NCAR pressure levels.
- Handoff task 4 (`sec:newbasins`) is not written.
