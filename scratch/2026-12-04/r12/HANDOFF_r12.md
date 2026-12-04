# Round 12 for glacier.tex: what it needs before launch (4 Dec 2026)

Round 12 recalibrates the four paper-1 cases (`wolverine_general`, `gulkana_general`, `wolverine_added_10b`, `gulkana_added_10b`)
on current multi-calib, the same way as round 11 (`scratch/2026-12-03/r11/run.sh`). The launcher is `run.sh` here.
It needs one decision and one build first. Commit locally, never push, no Co-Authored-By.

## 1. Decide the upland precipitation knob (the user's call)

The precipMultip pair test (`scratch/2026-12-03/HANDOFF_precip_multiplier.md`) compares seed-42 searches of round 11 against
`<case>_pm` (`upland_precip: total`: `precipMultip@upland` searched in place of `frozenPrecipMultip@upland`). Same search, same
binary at the default. Status on 4 Dec:

| Case | round 11 best Q, cal / eval | `_pm` best Q, cal / eval | calibration fronts |
|---|---|---|---|
| wolverine_general | 0.871 / 0.840 | 0.913 / 0.866 | `_pm` dominates 5 of 8 round-11 trials; none of its trials is dominated |
| wolverine_added_10b | 0.876 / 0.837 | 0.893 / 0.863 | `_pm` dominates all 7 |
| gulkana_general | 0.924 / 0.670 | 0.925 / 0.717 | round 11 dominates 11 of 15 `_pm` trials in calibration; `_pm` holds out better |
| gulkana_added_10b | | | `_pm` search still running (calibration_r11) |

The glacier errors are about level in each pair. Compare `runs/<case>/calibration_r11_evaluation/evaluation.csv` with
`runs/<case>_pm/calibration_r11_evaluation/evaluation.csv` once gulkana_added finishes. The handoff's other checks (the upland
multiplier against its bounds, applied precipitation, MODIS melt-out of Gulkana HRU 1) still apply.

- **Adopt:**
  1. Merge `precip-multiplier` into multi-calib. Its changelog entry (101 in 0bcd9def) clashes with multi-calib's 101–104, so
     renumber it 105.
  2. Add `upland_precip: total` to the four cases in `cases.yaml`, then `./build_cases.py cases.yaml <case>` for each.
  3. Check every localParamInfo.txt has the `precipMultip` line and that modelDecisions.txt is unchanged (a rebuild keeps it).
  4. glacier.tex: the μ_snow^upland row of tab:calibrationParameters, the forcing table, and the two sentences on the upland
     multiplier at its bounds. `lemon_general_grus` and the stream cases' parents should switch too.
- **Keep the snowfall knob:** nothing to do; the cases are ready as they are.

## 2. Build summa_r12 (a fixed copy, so later merges don't change a running round)

After the decision, so it includes precip-multiplier if adopted. Configure as summa_r11 was:

```bash
cd ~/Research/SummaSundials/summa
git worktree add --detach ../summa_r12 multi-calib
cd ../summa_r12 && git submodule update --init --recursive
mkdir -p build/cmake_build_mizu && cd build/cmake_build_mizu
FC=/opt/local/bin/gfortran LIBRARY_LINKS='-llapack' cmake .. -DUSE_SUNDIALS=ON -DUSE_MIZUROUTE=ON -DUSE_MPI=ON \
  -DSPECIFY_LAPACK_LINKS=ON -DCMAKE_BUILD_TYPE=Release -DSUNDIALS_DIR=$HOME/Research/SummaSundials/sundials/instdir/lib/cmake/sundials
FC=/opt/local/bin/gfortran LIBRARY_LINKS='-llapack' make -j8
ls ../../bin   # summa_sundials_mizuroute.exe (spin-up) and summa_sundials_mizuroute_opt.exe (calibration)
```

Don't commit `-a` in a worktree: it stages the `external/` symlinks over the submodules.

## 3. Launch

```bash
~/Research/SummaSundials/summa_glacier_workflow/scratch/2026-12-04/r12/run.sh > runs/logs/r12.log 2>&1 &
```

- It spins up each case again (30 cycles of WY2005), then runs seeds 42 and 43 at 32 × 15 with 4 ranks, two searches at a time,
  and evaluates each.
- It writes `calibration_r12` and `calibration_r12_s43`; rounds 10 and 11 stay.
- Round 11 took about 18 h on 8 cores. Start it when the cores are free: on 4 Dec gulkana_added_10b_pm was still calibrating,
  with Lemon's r11 evaluations and three stream reruns.
- It starts `caffeinate` itself and sets `OMPI_MCA_mpi_yield_when_idle=1`.

## What changed since round 11 (multi-calib 01ed6791 → now)

Only these reach the paper cases (no streams; `groundwatr bigBuckt`; `deepTherml none`):

| Entry | Change | Effect on the paper cases |
|---|---|---|
| −104 | Frozen area counts only root-zone ice that caps the surface | Seasonal frost in spring thaw. In gulkana_wolverine: Wolverine unchanged; Gulkana uplands −44 mm surface runoff per 15 months; routed −0.4% |
| −101 | Runoff over soil thawed above frozen ground leaves at the lowest thawed layer's temperature, heat exchanged | Small soil-heat change in spring thaw; no stream temperature here |
| −100 | Faster van Genuchten and conductivity powers | Last-digit differences |
| (105) | precipMultip, only if adopted | The upland precipitation |

The rest are stream or MODFLOW only (stream shade, reach depth, reach ice, stream_temp gating, GWE), or don't apply: −99 and
−103 act on `bbLatflow` lateral flow, and 102 on per-layer trial parameters.

The four cases' inputs are unchanged since round 11 (workflow ecab47f, 6f6b53c). They need no rebuild unless precipMultip is
adopted.

## After it finishes

- Compare with round 11 on `evaluation.csv` and pick the paper trials as before. Update tab:calibrationParameters and its `\atlim`
  marks, the results figures and tables, and the end-of-run glacier figures.
- **Spin-up result in glacier.tex.** Frozen ground is now its own subsection, 2.4 (`sec:frozen-ground`), with the model only. The
  spin-up paragraph (`Initial conditions and spin-up`) carries a `%From the round-11 spin-up states` comment:
  - round 11 (1 Oct 2005): no upland soil kept ice through the summer (≤ 0.15, autumn frost), and Gulkana's debris base held
    0.19–0.25 at −2 °C;
  - write the round-12 result there as a sentence: whether any upland keeps permafrost after spin-up, and where the debris
    stays frozen. Read it from `runs/<case>/spinup/cycle_*.nc` or the evaluation's `*_restart_2005100100_spinup*` states.
  - The thaw comes from the calibrated upland snow (about ×2.5 at Gulkana), which insulates the ground to +1 to +4 °C.
  - ESA CCI maps −0.7 to −2 °C there.
  - At the default parameters, `gulkana_test` spins up with permafrost: ice below 2.5 m, and the top HRU frozen through 4 m at
    −4.6 °C.
  - If round 12 (or precipMultip) cuts the upland snow, permafrost can appear, and the paragraph must say so.

## Test cases (done 4 Dec, separately)

All glacier test cases now start from a spun-up state (`runs/spinup.py <case>`; a case with no calibrate dates cycles its first
forcing year), not the frozen 4 m column of the built cold state:
- workflow `tests/gulkana_wolverine_testcases`, `tests/gulkana`, `tests/wolverine`;
- summa_test_cases `gulkana_wolverine` (558ca0c);
- summa multi-calib and develop `utils/test/test_calibration/gulkana_wolverine`.
