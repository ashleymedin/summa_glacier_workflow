# Lemon Creek: restart after area-conserve merges (written 3 Dec 2026)

The Lemon work is on hold until SUMMA branch `area-conserve` is merged into multi-calib. That branch makes area changes conserve mass and energy: reach growth, wetland opening and glacier domains. Its first-step stream runoff artefact (branch `first-step-runoff`) has to be fixed first. After it lands, every Lemon run on older builds is stale: both the parent calibration and the stream reruns.

Background: `scratch/2026-12-02/HANDOFF_lemon.md` (wrong annual shape), `HANDOFF_lemon_bed_reach.md` (reaches under the ice), `HANDOFF_conservation.md` (which options are gone).

## Where things stand

| Piece | State |
|---|---|
| SUMMA `rain-multiplier` (`liquidPrecipMultip`, rain times a multiplier, default 1, bounds 0.5–3) | Branch at b291387b on multi-calib 18b12fb5, changelog entry 101. **Not merged: the user decides.** Worktree `summa_lemon`, built in `build/cmake_build_mizu`. |
| Reach friction over the open length only (open-fall) | Merged into multi-calib as f2151299, with no changelog entry. Worktree `summa_openfall` can be removed. |
| `lemon_grus_snow` `calibration_rain` (seed 42, then seed 43 as `calibration_rain_s43`) | Running from `scratch/2026-12-02/rain_mult/lemon_rain.sh` on pre-conservation builds: seed 42 on `bin_old`, seed 43 on `summa_rain/bin` (30405030). The user said to let it finish. Treat its trials as a guide to the rain and snow multipliers, not as the final calibration. |
| `lemon_stream_grus` (3 GRUs) | Rebuilt on 18b12fb5 + rain-multiplier, with `aquiferTemp` + `bedStore` and bed-stem reaches (`grow: true`), and spun up (`scratch/2026-12-02/lemon_bed/run_cons.sh`). Reruns `cons` / `cons_rain` of trial 458 are unscored. |
| 1-GRU `lemon_stream` | Deleted, along with its cases.yaml entry. |

The `lemon_grus_snow` search in cases.yaml covers upland snow `upland_snow_grad: [0.8, 1.6]` (1.6 matches the stakes' glacier snowfall at the same elevation) and `liquidPrecipMultip: [0.7, 2.5]`.

## Restart steps

1. **SUMMA.**
   - Confirm `area-conserve` (and `first-step-runoff`, if separate) is in multi-calib.
   - Ask the user whether to merge `rain-multiplier`. If it stays a branch, rebase it onto multi-calib in `summa_lemon`.
   - Then set entry 101's hash in `docs/assets/changes_fromV3Summa.txt` to the new code commit, and renumber if multi-calib has added entries.
   - Rebuild with `FC=/opt/local/bin/gfortran LIBRARY_LINKS='-llapack' make -j8`.
   - Never `commit -a` in a worktree.
   - Once `calibration_rain_s43` has ended, `summa_rain` can be removed. `summa_lemon` is the build to use.
2. **Read the finished `calibration_rain` searches.** Use them to narrow the bounds, not to pick the final trial. For the best trials, check:
   - April–May gauge flow (trial 458 gives 0.3–0.5 of observed; June–July about 1.3×);
   - upland melt-out: HRU2 never melted out and HRU7 melted out in late September under 458;
   - that no HRU keeps snow from year to year;
   - the multiplier values against the stakes.

   Output files list HRUs in GRU order (1,2,8,3,4,9,5,6,7,10): index them by `hruId`. Tools are in `scratch/2026-12-02/lemon_shape/`: `monthly.py`, `annual.py`, `rain_snow.py`, `snow_hru.py`.
3. **Recalibrate `lemon_grus_snow` on the new build.** Copy `lemon_rain.sh` into that day's scratch, with `SUMMA_DIR=summa_lemon` and new names (for example `calibration_cons`). It rebuilds, spins up, then runs 32 × 15 on 4 ranks for each seed. Each seed takes about 2 days. Start `caffeinate -ims` with it.
4. **Stream case on the chosen trial.** Copy `scratch/2026-12-02/lemon_bed/run_cons.sh` and change the trial and the calibration folder. It rebuilds the case, checks the decisions are `gwTemp aquiferTemp` / `hyporhTdyn bedStore`, spins up and reruns.
   - Score the reruns with `lemon_shape/monthly.py` (the gauge segment is the one with the largest `upArea`).
   - Check that each reach stops at the modelled ice at the end of the run with `scratch/2026-12-01/lemon_lakes/plot_lemon_end.py`. On 2 Dec the open lengths were R1 2240 of 4832 m, R2 3401 of 4749 m and R3 4235 of 11349 m.
5. **Paper.** Redraw Figs 10 and 14 (`streamtemp/glacier_forcing_runs.tex`, svn) from that run. Fig 14 draws the unopened path under the ice dashed.

## Reference numbers (trial 458; T RMSE 2018 on, Q KGE WY2006–21)

| run | T RMSE (K) | Q KGE |
|---|---|---|
| old figure run (straight reaches, air-temperature groundwater) | 0.95 | 0.783 |
| `aq`: aquiferTemp + bedStore, 2 Dec build | 1.04 | 0.783 |
| `aq_rain`: upland snow 1.6, rain ×1.75 | 0.96 | 0.737 |

- **Rain preview:** summer warms through the season (June 3.2 °C to September 3.9 °C), but the peak is in October, about six weeks late. May is still about 0.9 K too warm.
- **What multipliers alone won't fix:** the late peak and the warm May are about where and when the water warms, not how much falls.
- **Conserving bucket:** it stays at 1.5–3 °C through winter, which warms the spring reach (`HANDOFF_conservation.md`). A fix that keeps the bucket's heat in the top bedrock layer is under discussion and may land with or after area-conserve.
- **Gauge departure:** USGS 15052000 summer flow drops from WY2022 while the forcing and the mass balance don't, so don't chase WY2022+ discharge.

## Cleanup once the restart has its own runs

Ask the user before deleting.

- `runs/lemon_stream_grus`:
  - test input copies: `summa_inputs_{aqtemp,atgw0,gwsoilBase,lemon_grus,nogrow,onelake,w0.26,w0.5,win30,win45,win45a1,win60}`;
  - old reruns in `calibration_snow_rerun`.
- `runs/lemon_grus_snow`:
  - `calibration_wgms` (stopped, 51 MB) and `calibration_stakesrain_stopped`;
  - `summa_inputs_{bf5ddb11,r10,rain1.5,stakesrain}`;
  - `calibration_rain*` once the new calibration supersedes it.
- Worktrees `summa_openfall` and `summa_rain`.
