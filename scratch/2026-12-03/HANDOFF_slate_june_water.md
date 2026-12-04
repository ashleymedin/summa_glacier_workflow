# Handoff: Slate's missing late-June water (3 Dec 2026)

For the coldstream paper. Part of sorting out Slate's early-summer rise; siblings are `HANDOFF_slate_runoff_mat.md`,
`HANDOFF_reach_friction.md`, `HANDOFF_mizuroute_hydraulics.md`, `HANDOFF_reach_breakup.md`. Commit locally, never push, no
Co-Authored-By.

## The problem

A reach's warming goes as 1/Q, and Slate is short of water exactly when it is too warm (trial 113, map shade, permafrost-map start,
`pfshd`; from the corrected `scratch/2026-12-03/slate_rise/rise.py`):

| Half-month | Gauge (°C) | Inflow (°C) | Model outlet (°C) | Qobs / Qsim (m³/s) |
|---|---|---|---|---|
| early June | 4.7 | 5.2 | 6.5 | 5.0 / 3.9 |
| late June | 7.8 | 8.3 | 11.9 | 3.1 / 2.0 |
| early July | 9.6 | 9.8 | 13.1 | 3.0 / 3.0 |

Late June is 35% low. The missing water is probably cold: late snowmelt in the upper basin, or drainage perched on the frost table
as the active layer thaws. Adding it would cut the reach warming and the inflow temperature at once, so it is likely the biggest
single lever.

## To do

1. Split the June hydrograph by HRU and source (melt, rain, surface runoff, soil drainage, aquifer baseflow) from the `pfbud` day
   output (`runs/slate_stream_org_ir/mc_org_ir_rerun/sample_113_pfbud/output/*sample000001_day.nc`). Output HRUs are ordered by GRU:
   hruId = [1 2 3 10 4 5 6 11 7 8 9 12]; stream HRUs are 10, 11, 12. Use hruId lookups, never positions.
2. Check the snow: SNOTEL (HRU 7 target) melt-out date, and MODIS SCA by elevation band in June. Is the high snow gone too early?
   (Upland snow rise, `frozenPrecipMultip@upland` 1.20.)
3. Check the active layer: does drainage above the frost table reach the stream in June, or does it sit in the soil until July?
   (`f_impede`, `kAnisotropic`, layer transmissivity on this branch.)
4. Check the June forcing (Bettles wet days, `HANDOFF_slate_forcing.md`) against the gauge's June rain events.
5. Any fix: rerun 113, score with `stream_shade/shade_scores.py` and `slate_rise/rise.py`.

Note `rise.py` was buggy before 130bd7a (read land HRUs 8, 9 for reaches); numbers from earlier runs need redoing.

---

# Results (3 Dec, late): the ground is frozen to infiltration all summer, because rootingDepth is 2 m

Scripts in `scratch/2026-12-03/slate_june/`. All reruns of 113 on the maps' start with the map shade (`inputs_pf`), on the
summa_layerk build with runoff-mat (e19400d7), so `pfinf` is the reference, not `pfbud`. `pfinf`, `pfr50` and `pfr100` are kept
(`rerun_root.sh`); they write the infiltration diagnostics and the soil layers.

## Not a forcing or snow problem

- **Rain (`june_rain.py`).** ERA5's June rain is already above both stations. The gauge's June rises nearly all follow rain in
  the forcing, but the model barely answers: 8 Jun 2006 gauge 3.9 → 8.0 m³/s, model 2.8 → 3.2; 3 Jun 2010 gauge 4.3 → 10.8,
  model 0.7 → 1.2.
- **Snow (`meltout.py`, MODIS MOD10A1F by elevation band, `modis_bands.sh`).**
  - The model's band melt-out is within a few days of MODIS in most years. The high band melts 1–2 weeks early in 2008 and 2009.
  - MODIS shows almost no snow (fSCA ≤ 0.04) in any band by 15 June. No late snow is left to feed late June.
  - HRU 7 melts out 4–23 days after SNOTEL 958.
- **Volume.** Summed over May–June, the gauge and the model agree (20.2 vs 20.1). The model's late-May peak is too big (11.1 vs
  10.0) and June too small. Late-June rain alone (2.3 m³/s) is less than the gauge (3.1), so the gauge is draining stored water.

## The water never gets into the soil (`sources.py`, `infil.py`)

- **Melt runs straight off.** In late May, snowpack outflow is 11.8 m³/s and surface runoff 11.7. Soil lateral flow is at most
  0.36 m³/s, and drainage to the aquifer and aquifer baseflow are zero all summer.
- **The thawed soil is nearly dry.** Thaw reaches 0.9 m by late June on the low and mid HRUs (0.5 m on the high ones). The
  organic mat (θsat 0.9) holds only 0.12–0.24, the mineral layers 0.09–0.14 of 0.43, and nothing is perched on the frost table.
- **The cause is the frozen area.** It is computed from the ice in the root zone (`soilLiqFlux.f90` ~L1473–1494, then
  `soilIceScale` 0.13 m, `soilIceCV` 0.45), and `rootingDepth` is 2 m. On Slate that zone holds the ice-rich permafrost.
  - Frozen area is 0.85–0.95 in May, 0.64–0.92 in late June, and stays at 0.90 on the high HRUs all summer.
  - So 70–90% of rain plus melt leaves as surface runoff.
- **Every case has rootingDepth 2.0 m** (all 28 `localParamInfo.txt`). That includes the glacier basins' uplands; Gulkana has
  mapped permafrost.

## A shallower root zone alone overshoots

Same trial 113 parameters; flow in m³/s by half-month, mean 2006–2011:

| rootingDepth | late-May frozen area, HRU 1/2/3 | 05b | 06a | 06b | 07a | 09a | Q KGE | May–Jun | Jul–Sep |
|---|---|---|---|---|---|---|---|---|---|
| gauge | | 10.01 | 4.96 | 3.09 | 2.97 | 2.06 | | | |
| 2 m (`pfinf`) | 0.83 / 0.84 / 0.94 | 11.14 | 3.85 | 1.99 | 2.93 | 1.35 | 0.78 | 0.71 | 0.43 |
| 1.0 m (`pfr100`) | | 7.46 | 2.71 | 1.48 | 1.58 | 1.93 | 0.53 | 0.53 | −0.21 |
| 0.75 m | | 6.45 | 2.37 | 1.44 | 1.60 | 2.02 | 0.46 | 0.42 | −0.23 |
| 0.5 m (`pfr50`) | 0.17 / 0.23 / 0.38 | 4.94 | 2.01 | 1.44 | 1.62 | 2.19 | 0.36 | 0.24 | −0.23 |
| 0.25 m | | 2.95 | 1.58 | 1.52 | 1.73 | 2.66 | 0.21 | −0.02 | −0.22 |

- With 0.5 m, the frozen area is gone by mid-June and runoff is 1% of the input from late June on.
- The soil then keeps the water instead of draining it in weeks. Late June gets *less* (1.44), May–September flow falls from 30
  to 22–23 m³/s (half-month sums), and the surplus comes out in September (2.2 against the gauge's 2.1, where 2 m gives 1.35).
- Trial 113's soil parameters were searched around ground that refuses water. The mat has to drain the stored water within
  2–4 weeks, which it can't today: it stays below saturation, and lateral flow needs saturated layers.
- **Water temperature (`rise.py`).** `pfinf` matches `pfmat`, the other session's runoff-mat run. A shallow root zone on its own
  makes late June warmer, because there is less water:

  | Run | Outlet (°C) | Inflow (°C) |
  |---|---|---|
  | 2 m | 10.1 | 3.1 |
  | 1.0 m | 11.1 | 5.0 |
  | 0.5 m | 11.1 | 5.0 |
  | gauge | 7.8 | |

## Recommended next step (not done; the user decides)

Search Slate with a tundra root zone (0.3–0.5 m; Arctic tundra roots sit in the top 0.2–0.3 m) together with the mat's drainage:
`kAnisotropic`, mat `k_soil`, mat `vGn_alpha`/`vGn_n` (peat drains faster than n = 1.5), and `f_impede`. Run it on the
`wet_days_bettles` forcing. Score late June with `infil.py` and `rise.py`.
- `rootingDepth` also sets transpiration's reach. Changing it for the general setup touches every case and needs the glacier
  basins rechecked.
- An alternative that leaves roots alone is a code option that counts only ice above the frost table, or within a fixed depth,
  for the frozen area. That changes a BE solution (`-` entry).

---

# Update (4 Dec): frozen area from the ice capping the surface, merged into multi-calib

The frozen area was switched on in September (entry −76: 11bbe07b on multi-calib, 6bda206f on develop; before that it was
always 0). Non-stream cases changing is fine, because glacier.tex is going to round 12.

- **SUMMA multi-calib e31b393a (commit d820622c, changelog −104, 7595e74b).**
  - The frozen area uses only root-zone ice that caps the surface. Each layer's ice counts by how frozen the layers above it are
    (running min of ice/0.01).
  - Ice under a thawed layer no longer seals the ground. Columns with no ice, and columns frozen from the top, are unchanged.
  - Derivatives are carried. Also on develop: 7f3a10b3, merged as 93fb7e3f, changelog −104 (ebaf5063).
- **In layer-params (5bc7df7f) and layer-transmissivity (aaa19e7f)**, both rebuilt; their source equals multi-calib. Runs on summa_slate or summa_layerk include frozen-cap and runoff-mat.

Trial 113, maps start, same parameters, rootingDepth 2 m (`rerun_frzcap.sh`; the test worktree was layer-transmissivity +
d820622c, now removed):

| Run | 05b | 06a | 06b | 07a | 09a | Q KGE | May–Jun | Jul–Sep | late-June outlet / inflow (°C) |
|---|---|---|---|---|---|---|---|---|---|
| gauge | 10.01 | 4.96 | 3.09 | 2.97 | 2.06 | | | | 7.8 / |
| before (`pfinf`) | 11.14 | 3.85 | 1.99 | 2.93 | 1.35 | 0.78 | 0.71 | 0.43 | 10.1 / 3.1 |
| frozen-cap (`pffc`) | 11.10 | 2.90 | 1.18 | 1.43 | 1.85 | 0.71 | 0.67 | −0.25 | 11.5 / 5.3 |
| frozen-cap, kAnisotropic 75.3, fieldCapacity@upland 0.13 (`pffcfk`) | 10.86 | 3.49 | 2.64 | 2.68 | 1.53 | 0.74 | 0.73 | 0.19 | 10.7 / 5.9 |

- **Spring is kept.** The frozen area stays 0.88–0.97 in early May, while the top is frozen, and the late-May peak stays.
- **Summer opens.** It falls to 0.02–0.12 by early June and to 0 after.
- **Trial 113's soil can't use it.** Infiltrated water fills layers below `fieldCapacity`, which can't drain laterally, and
  evaporates.
  - Raising `kAnisotropic` five-fold brings late June most of the way back (2.64 against 1.99, gauge 3.09).
  - Both parameters are in the Slate search already, so round 12 can find this.
  - Water temperature is the trade-off: the drained water leaves from warm upper layers.
- **Cost and regression.** Slate physics time didn't go up (38 s against 85 s, under different load). gulkana_wolverine runs
  through.
- **rootingDepth stays 2 m.** With frozen-cap, a shallow root zone only cuts the spring frozen area, as `pffc50` showed (late-May
  peak 4.8).

## Where else it changes things (gulkana_wolverine, 4 Dec)

Old (3dd5bd43) and new (e31b393a) builds; develop old and new give the same numbers.

- **The test case started too cold.** `glacier_cold_state.py` puts every soil layer at the first-year air temperature + 1.5 °C
  (liquid 0.2, no ice): a frozen 4 m column on five of the six uplands (−0.9 to −5.9 °C).
  - The calibration cases never see this: `spinup.py` replaces their cold state.
  - The test case was never spun up, so its deep ice survived the summer.
  - Now spun up over 30 cycles of WY2009 (workflow 2792d6a, `spinup.py --start`; summa_test_cases 558ca0c; README step 98f4803).
    Wolverine soil comes out +1 to +5 °C with no ice. Gulkana 1330 and 1700 m are unfrozen below the autumn frost; 2046 m keeps
    permafrost below ~1 m.
- **From the spun-up state:**
  - Wolverine: no change at all; surface and routed runoff are identical.
  - Gulkana 1330 and 1700 m (seasonal frost): the top is thawed over lingering frost 8–14% of the time in June–August. Surface
    runoff falls 44 mm on each over 15 months.
  - Gulkana 2046 m (permafrost): the frozen area goes from 0.98 to 0.82, and about 210 mm moves from surface runoff into
    infiltration.
  - Debris: surface runoff 333 → 329 mm. The glacier ice under debris is not soil ice and never counted.
  - Routed runoff: Gulkana −0.4% (5.5 of 1483 mm), Wolverine unchanged. Runtime unchanged.
- **Spun-up calibration cases have no upland permafrost** (1 Oct 2005, Wolverine, Gulkana and Lemon general), so there it acts in
  spring thaw only.
- **Still starting frozen, not spun up:** `gulkana_test` (all three uplands, −2.9 to −6.7 °C) and multi-calib's `gulkana_wolverine`
  (Gulkana HRUs 2, 3; develop's copy too). `wolverine_test` starts above freezing.
