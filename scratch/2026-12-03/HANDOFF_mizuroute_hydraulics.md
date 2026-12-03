# Handoff: reach depth and velocity from mizuRoute (3 Dec 2026)

For the coldstream paper. Part of sorting out Slate's early-summer rise; siblings are `HANDOFF_slate_runoff_mat.md`,
`HANDOFF_slate_june_water.md`, `HANDOFF_reach_friction.md`, `HANDOFF_reach_breakup.md`. Commit locally, never push, no
Co-Authored-By.

## The problem

Slate's reach hydraulics in late June (trial 113, `pfbud` rerun,
`runs/slate_stream_org_ir/mc_org_ir_rerun/sample_113_pfbud`, outputs `scalarStreamDepth`, `scalarStreamVelocity`,
`scalarStreamWetFrac`):

- Myrtle: depth 0.04 m, velocity 2.3 m/s, Q 0.73 m³/s.
- Upper Slate: similar, 4–7 cm at 2–2.7 m/s, Q 1.0.
- Lower Slate: depth 2.3 m, velocity 0.08 m/s.

Neither looks physical. The warming over a reach depends on wetted area and Q, not on depth, so this matters less for the
temperature than it looks, but it does set the column's heat capacity, the ice cover thickness it can hold, the Manning roughness
under ice, and the residence time (lower Slate at 0.08 m/s holds water ~1.5 days in the sun).

## How it is computed

`summa_layerk/build/source/mizuroute/mizuroute_coupling.f90`, `get_mizuroute_reach_hydraulics` (~L593):

- wetted width = R_WIDTH × wetFrac, wetFrac = min(1, (Q/Q_ref)^b), floor 0.05 (b = 0.32 for Slate, `project_wetted_width`).
- depth = reach volume / (length × wetted width); Manning normal depth when the volume is empty.
- velocity = Q / flow area at max(depth, normal depth).

Slate's routing: `methods = "3"` (kinematic wave), `mann_n = 0.01`, `wscale = 0.00101355` (R_WIDTH ≈ wscale·√area: about 7 / 10 / 14
m), slopes 0.036 / 0.013 / 0.005 (`runs/slate_stream_org_ir/mizuroute.param`, `topology.nc`).

## Suspects

1. `mann_n = 0.01` is glass-smooth; gravel/cobble mountain streams are 0.03–0.07. That gives the thin fast upper reaches.
2. Lower Slate's 2.3 m: KW storage at a slope of 0.005 should not hold that much. Check REACH_VOL against Manning normal depth over a
   summer; check whether ice-cover roughness (the n_eff under ice, ~L640+) is still raised in June, or whether a leftover volume from
   break-up sits in the reach.
3. Measured channels: USGS field measurements (the same ones used for b) give width, depth, velocity at the gauge — compare.

## To do

1. Tabulate depth, velocity, Manning normal depth and REACH_VOL per reach by month for one year.
2. Try mann_n 0.04 (and Q_ref/b as set) on trial 113; see what changes in depth, velocity and water RMSE.
3. Check the glacier stream cases' mizuroute.param for the same n.
4. Any SUMMA coupling change: branch off multi-calib, changelog entry, merge into layer-params → layer-transmissivity.
