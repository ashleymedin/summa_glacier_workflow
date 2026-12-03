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
