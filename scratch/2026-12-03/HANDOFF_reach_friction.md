# Handoff: friction heat on steep reaches (3 Dec 2026)

For the coldstream paper. Part of sorting out Slate's early-summer rise; siblings are `HANDOFF_slate_runoff_mat.md`,
`HANDOFF_slate_june_water.md`, `HANDOFF_mizuroute_hydraulics.md`, `HANDOFF_reach_breakup.md`. Commit locally, never push, no
Co-Authored-By.

## What the code does

`summa_layerk/build/source/engine/streamTemp.f90` ~L200–208: friction heat = ρ g Q · drop / (reach area · wetFrac), with drop =
slope × length (or the ice-front to outlet elevation difference on glacier reaches). It goes into the stream column's energy
(`snowLakeSoilGlceNrgFlux.f90` L340). All of the fall becomes heat in the reach: ΔT = g·drop/c.

## Slate numbers (pfbud, late June)

- Myrtle (seg 1): 15.4 km, slope 0.036, drop 549 m → 1.29 K at most; friction 37 W/m² against G 62 W/m².
- Upper Slate (seg 2): 17.2 km, slope 0.013, drop 227 m → 0.53 K; friction 14 W/m².
- Lower Slate (seg 3): 10.8 km, slope 0.005, drop 57 m → 0.13 K.

## Question

The physics is right as an upper bound (all potential energy dissipated as heat). What is not clear:

1. Is it double-counted? The water arrives at the reach as lateral inflow spread along the reach, so on average it falls half the
   drop, not the whole of it. The reach inflow from upstream falls the full drop. Check whether weighting by where the water enters
   (upstream inflow × drop + lateral × drop/2) is the right form.
2. Does friction heat on a reach this steep leave by exchange with the air and bed fast enough that it should be in the column at all
   (it is in the column; the column's surface exchange should handle that — check the budget closes).
3. Compare with the literature (Webb & Zhang 1997; Caissie 2006: friction usually < 5% of the budget except in steep streams).

Glacier reaches use the front-to-outlet drop, so any change also moves Wolverine and Gulkana; rerun 420/440/454/465 with
`scratch/2026-12-03/stream_shade/rerun_glacier.sh` and Slate 113 with `stream_shade/rerun_budget.sh`.

## Result (3 Dec, late)

Branch `reach-friction` 72e77110 (worktree `summa_shade`, off multi-calib f653168a), not merged. Friction now uses the discharge that
falls each part of the reach: qUp + qLat/2 on a slope reach, qUp + qLat below a glacier front. That is SNTEMP's 9805·Q·S/W
(Theurer et al. 1984) integrated along a reach with uniform lateral inflow. It also matches the column's advection, which treats
the outflow as qUp + qLat, not mizuRoute's qOut. No changelog entry (post-V3 stream code, like the open-fall fix).

1. Yes, it was double-counted on headwater reaches. Slate 113 (`pffric`, built on layer-transmissivity + the fix in `summa_fric_lk`),
   Jun–Jul friction: Myrtle 49.5 → 24.7 W/m², Upper Slate 19.1 → 9.6, Lower Slate 11.0 → 10.3. June 9.66 → 9.10 °C (gauge 6.36),
   other months −0.1; bias +1.22 → +1.06, KGE 0.504 → 0.523. Friction explains 0.56 K of June's 3.3 K excess, not all of it.
2. The heat closes: each liquid layer gets θ·F/h_liq, which sums to F per wetted m², the same area the advection is spread over. It
   then leaves through the column's surface/bed exchange and outflow like any other heat. A frozen-solid column (h_liq ≈ 0) drops it,
   but such a column carries no flow anyway.
3. Myrtle at 3.6% is the steep case where the literature says friction matters; ~25 W/m² against G 62 is in that range.
4. Glacier trials 420/440/454/465 (`fric` vs `shd`): < 0.01 K in every month, scores identical. Friction there is 380–2600 W/m²
   because the open reach below the front is short; the warming it can give is bounded by g·drop/c all the same.

Scripts: `reach_friction/rerun_glacier.sh`, `rerun_budget.sh`, `fric_compare.py`.
