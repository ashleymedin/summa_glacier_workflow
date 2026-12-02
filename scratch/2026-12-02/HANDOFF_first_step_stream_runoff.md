# First-step stream runoff of about −11 m/s (SUMMA multi-calib)

## The problem
On the first step of a run from a cold state, a GRU with a stream domain hands the channel a surface runoff of about
−11 m s⁻¹, about 40 km of water over the GRU in one hour. It came to light in the area-conservation work (branch
`area-conserve`), which no longer hides negative runoff.

On multi-calib it is hidden: `run_oneGRU.f90`, just before the first `qOverland` call, sets a negative
`basin__TotalRunoff` (and `basinNrgFlux`) to zero when `ixStreamHRU > 0`. That clamp is meant for open-water evaporation
exceeding the runoff on a dry day. A clamp that zeroes water does not conserve it, and here it hides a real start-up
error.

## What the run showed
- Case: `runs/gulkana_general_stream/calibration_s43_rerun/sample_465_areafix` (Gulkana general, trial 465), spin-up from
  cold, step 1 = 2004-10-01 00:00, GRU 1.
- `CLAMP qTot -1.1117E+01  SurfaceRunoff -1.1117E+01  ColumnOutflow 0  AquiferBaseflow 1.27E-08  SoilDrainage 1.26E-08
  basinNrgFlux -1.27E+10`: all of it is `basin__SurfaceRunoff`, so it is the stream domain's `scalarStreamRunoff`.
  In run_oneGRU's runoff loop, `typeDOM==stream` adds `scalarStreamRunoff*fracDOM`; the comment there says these are
  the previous step's values, since the stream runs in the network pass.
- In the same step the stream domain's water layers jump by +3.17×10⁸ m³ over its area (measured just before and after
  the area update). The stream HRU (HRU 4) goes from DOMarea 34 653 m² (the whole HRU at the cold start) to 2 985 m²
  (the open part of the path, `reachOpenFraction`).
- Wolverine added (trial 420) shows the same: lake +4.5×10⁸ m³ at the first step, twice (spin-up and run).

## Likely cause (check, not confirmed)
At step 1 the stream domain has no previous network pass, so `scalarStreamRunoff` and/or the water column hold their
cold-state values. Rain plus melt less evaporation over a reach of 34 653 m² that shrinks to 2 985 m², with the water
column imposed from a reach depth that is not yet set (`scalarStreamDepth`, see `liqImpose` in coupled_em's stream
branch), can give a huge negative water-column change booked as runoff.

Look at:
- how `scalarStreamRunoff` is formed and when, in streamTemp.f90 `run_streamNetwork` and coupled_em;
- `scalarStreamDepth` at step 1;
- the cold state's stream-domain lake layers (`runs/<case>/summa_inputs/coldState.nc`: hru 4 dom 2 for Gulkana general,
  `mLayerDepth` 0.2 and 0.8 m).

## How to reproduce
- Build: worktree `~/Research/SummaSundials/summa_areadbg`, branch `area-conserve` (commit 4b235147). It has prints
  CLAMP, DEBT0, AREAMOVE, SETSNOW, AREADEBT and AREADBG.
- Build with `env FC=/opt/local/bin/gfortran LIBRARY_LINKS='-llapack' cmake --build build/cmake_build_mizu --target all -j 8`.
  Its `external/` holds symlinks: never `git commit -a` there.
- Run: in the sample folder above, `OMPI_MCA_mpi_yield_when_idle=1 /opt/local/bin/mpirun -np 2
  ~/Research/SummaSundials/summa_areadbg/bin/summa_sundials_mizuroute_opt.exe -c config.toml`. The driver needs 2 ranks;
  CLAMP appears in the first seconds.
- That branch also crashes at step 2 (layerMerge, HRU 4 upland). That is the branch's own snow move scaling stale snow
  layers on a zero-area upland to nothing, not this bug. To see only this bug, put the same CLAMP print on multi-calib
  instead.

## Wanted
- Find why the first step's stream runoff is about −11 m/s and fix it at the source, so the water column starts
  consistent with its first area and reach depth.
- Then the negative-runoff clamp should only ever see small open-water evaporation deficits.
- Work in your own worktree off multi-calib (other sessions share ~/Research/SummaSundials/summa).
- Commit locally, never push, no Co-Authored-By. Comments one line, no history. No changelog entry for a fix to post-V3
  stream code.
- Report the fix's hash to the user; the area-conserve branch (other session) rebases on it.
