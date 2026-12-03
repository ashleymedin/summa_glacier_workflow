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
