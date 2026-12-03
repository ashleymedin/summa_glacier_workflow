# Handoff: reach ice break-up too late in early May (3 Dec 2026)

For the coldstream paper. Same question as Wolverine's spring jumps. Siblings: `HANDOFF_slate_runoff_mat.md`,
`HANDOFF_slate_june_water.md`, `HANDOFF_reach_friction.md`, `HANDOFF_mizuroute_hydraulics.md`. Commit locally, never push, no
Co-Authored-By.

## The problem

Slate in May is about −1 K. The gauge is open at 0.55–1.2 °C in early May while the model reach stays at 0 °C under cover: lower Slate
still carries 1.57 m of ice in early May (`pfbud`, `scalarLakeIceThick`). Wolverine's spring jumps are the same break-up question.

## How it works

`summa_layerk/build/source/engine/lakeIceCover.f90`: the cover breaks up when it is thinner than `lakeIceMinThick` (5 mm in flowing
water, Wanders et al.) or cannot absorb the step's energy. Snow on a thin cover insulates it. Rivers in reality break up
mechanically (rising discharge lifts and fractures the cover) well before the ice melts in place.

## To do

1. For each Slate reach and Wolverine, plot ice thickness, snow on ice, Q and water temperature against the gauge from April to June.
   Find when the model cover goes vs when the gauge leaves 0 °C.
2. Check whether 1.57 m is plausible (Slate river ice ~1 m by March?) — `HANDOFF_mizuroute_hydraulics.md`'s depth question is linked:
   a reach 2.3 m deep can freeze thick.
3. Consider a mechanical break-up criterion (e.g. Q rising past a multiple of winter Q, or a Beltaos-style stage rise), as a decision,
   energy-conserving (the ice returns to the water as ice).
4. Gulkana's fan aufeis (`project_gulkana_fan_winter_ice`) is a different case: keep it out of any change.
