# KW (and DW) reach volume drifts: REACH_VOL is a running sum of inflow minus outflow, and the Q-form scheme loses that water from the discharge

## Summary

In `kwe_route.f90` (and the same structure in `dfw_route.f90`), the reach routes discharge with the Q-form advection–diffusion
solver (`solve_ade`) and then updates the volume as a running sum:

```fortran
rflux%ROUTE(idxKW)%REACH_VOL(1) = rflux%ROUTE(idxKW)%REACH_VOL(1) + (Qupstream - Qlocal(nMolecule%KW_ROUTE-1,1))*dt
```

The Q-form scheme is not volume-conservative: the celerity comes from a three-point mean discharge and is re-evaluated every step,
and the outlet has a Neumann condition. Nothing ties `REACH_VOL` to the discharge profile the reach actually holds. Whatever the scheme
fails to pass downstream piles up in `REACH_VOL`, and that same water is missing from `REACH_Q`. In our runs the sum only grows:
each rising limb adds to it, and the recession never takes it back out.

## What we see

One KW reach with two upstream reaches (10.8 km, slope 0.0052, width 13.8 m, `mann_n` 0.01, `dt` 3600 s, `methods = "3"`), with
mizuRoute coupled to SUMMA. Hourly routing over six water years:

- `REACH_VOL` at 1 October: 3.6 thousand m³ (2005), 155 (2006), 189 (2007), 285 (2008), 363 (2009), 391 (2010), 476 (2011).
- It grows by 33–139 thousand m³ every melt season and does not drain. In March, at 0.001 m³/s, the reach holds about
  353 thousand m³, a mean depth of 2.4 m, about 1000× the Manning normal depth.
- ∫(Q_upstream + Q_lateral − Q_out) dt over each year equals that growth: 33–139 thousand m³/yr, 0.1–0.3% of the reach's outflow,
  is not delivered downstream.

Our two headwater reaches, which are fed at the outlet (`hw_drain_point = bottom_reach`), carry no volume and are unaffected.

## Consequences

- `REACH_VOL` cannot be read as the water in the reach. `REACH_ELE`, `FLOOD_VOL`, the water-quality exchange
  (`wq%vol_start`, `wq%vol_end`) and anything else built on it inherit the drift. Concentrations in a KW reach would be diluted by
  water that isn't there.
- The low-flow limiter (`pcntReduc`) bounds outflow by `REACH_VOL`. Once the volume has drifted up it never binds. If the drift
  goes negative, it would throttle outflow that the reach does hold.
- The water balance check (`dVol = REACH_VOL(1) - REACH_VOL(0)`) closes by construction, so it can't catch the loss.
- The discharge itself loses the water. The loss is small, but it never comes back.

## What we did on our side

Our coupling now reads the reach volume from the routed profile instead: Σ A(y_n(Q_i)) Δx over the KW/DW nodes, each at its Manning
normal depth, with the outlet lateral inflow spread along the reach. That fixes the depth we pass on. It doesn't fix the discharge,
which still loses the water, and it doesn't fix mizuRoute's own uses of `REACH_VOL`.

## Possible fixes

1. Diagnose `REACH_VOL` from the molecule profile (Σ A(Q_i) Δx), as above. The volume is then consistent with the discharge state,
   but the scheme still doesn't conserve mass.
2. Route in a conservative form (A–Q, or a finite-volume update of the storage with the outflow from the stored area). The volume
   and the discharge then agree, and nothing is lost.

## Reproducing

This should show up in standalone mizuRoute with any KW reach that has upstream inflow and a seasonal hydrograph: compare
`REACH_VOL` year to year at the same date, or Σ(Q_upstream + Q_lateral − REACH_Q)·dt over a year. We haven't tested Muskingum–Cunge
(`mc_route.f90` keeps the same running sum), which may drift less.

Version: we ran mizuRoute `28514dea` (Merge PR #619, `negative_qsurf`), as a submodule of SUMMA. Current `main` (`0843ee8`) has the same
behaviour. `kwe_route.f90` still calls `solve_ade` with its defaults (central difference, Neumann outlet, fully implicit), and it still
updates `REACH_VOL` as `REACH_VOL + (Qupstream - Qnode(nMolecule-1))*dt`. The upwind and absorbing-boundary options added to
`solve_ade` may change how much the volume drifts, but the volume is still not taken from the routed profile.
