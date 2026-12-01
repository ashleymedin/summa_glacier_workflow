# Handoff, 1 Dec 2026 (15:00 JST): Lemon Creek stream case

## What changed

**Growing reaches for split basins.** SUMMA's `reachDist` growth (merged in multi-calib, d1f8cd44) was wired only for one-reach cases.

- `reach_dist.py --grus` traces each GRU's own reach. It uses the `grus:` entry with water bodies kept and measures distance from that reach's outlet, in that GRU's grids only.
- `build_cases.py` runs it when a `stream: grus` case sets the case-level key `grow: true` (d569cf3).
- Open share of each reach at the start: Thomas 1.0, Ptarmigan 0.83, Lemon Creek 0.97. All three are fully open by 2021.

**`lemon_stream_grus` rebuilt** (d569cf3, 617105a, 977e8ac):

- The parent is `lemon_grus_snow`, not `lemon_grus`.
- Targets: discharge, mass_balance, wgms_gru, stream_temperature. `cal_obs`/`eval_obs` are the same as the parent's; Hugonnet is gone.
- Decisions: `deepTherml bedrockLyrs`, `gwTemp airTemp` (as the Wolverine and Gulkana stream cases since 5fe455a), `hyporhTdyn proxy`.
- Spun up. The pre-rebuild inputs are kept in `summa_inputs_lemon_grus` (untracked). `summa_inputs_nogrow` is a copy with `reachDist` zeroed.
- The lake chain is still the fixed 0.15 km² wetland in HRU 1, not `bed_lake.py`.

**SUMMA binary.** Worktree `summa_lemonstream` is at under-ice 68728d52 (Ashton heat transfer under ice cover, and reach heat into snow lying on the reach). That is multi-calib plus 2 commits, not yet merged. It is a separate build, so the under-ice session's `summa_gwtemp/bin` is untouched. If under-ice moves, rebuild:

```
cd summa_lemonstream && git checkout --detach under-ice
FC=/opt/local/bin/gfortran LIBRARY_LINKS='-llapack' SUNDIALS_DIR=$HOME/Research/SummaSundials/sundials/instdir/ cmake --build build/cmake_build_mizu -j 6
```

## Results: trial 458, no stream parameters searched

`run.sh` here does the spin-up and the reruns. Outputs are in `runs/lemon_stream_grus/calibration_snow_rerun/sample_458_{grow,nogrow}`, and `calibration_snow` links to `lemon_grus_snow/calibration`.

Water temperature at the gauge (the mizuRoute reach with the largest upstream area):

| Measure | Value |
|---|---|
| RMSE through Sep 2022 | 1.21 K |
| RMSE from Oct 2022 (held out) | 0.97 K |
| Monthly bias, May | +1.8 K |
| Monthly bias, June | +0.75 K |
| Monthly bias, September–October | −0.75 to −0.8 K |
| Monthly bias, winter | −0.2 to −0.3 K |

The simulated spring has sharp warm spikes, to about 10 °C in some Mays.

The driver's scores are the same with and without growth: KGE 0.749, temperature 0.975 K, WGMS G1 676 and G2 311 mm, stakes 342 mm. Growth only cools the summer water at the gauge, by 0.01–0.06 K, and only before 2021.

## Paper

- `glacier_forcing_runs.tex`: Fig 11 (`fig:lemon_best`, numbered 10 in the PDF) has new panels (g) and (h), the water temperature from the run with growth. The caption says so; the image height was raised to 0.8\textheight. Compiles to 50 pages.
- Backup is `.bak24`. An earlier `.bak22` was overwritten by mistake. It was only a backup, and `.bak21`/`.bak23` remain.
- The Fig 11 split labels now read "calibration / held out", as in the Wolverine and Gulkana figures (83664cc).
- `plot_lemon_runs.py` takes `temp:<case>:<rerun>:<suffix>:<label>` specs (91a50ab). The current command:

```
cd runs && python ../scratch/2026-11-30/plot_lemon_runs.py <tex>/figs/lemon_best.pdf \
  lemon_grus_snow:calibration:458:Added-data lemon_general_grus:cheap_adv:6:General \
  "temp:lemon_stream_grus:calibration_snow_rerun:458_grow:Stream case, reach grows"
```

## Also done today

- `plot_glacier_end.py` debris halo (152b3ed).
- Lemon Sentinel-2 imagery (9337f70).
- The Lemon coldStates were already in 00fe867.

## Still running, not mine

- `lemon_general_r10.sh` (round 10, then seed 43), then `lemon_added_wgms.sh` (`calibration_wgms`, `_s43`).
- The ERA5 CDS retry loop: still 54 of 264 months, nothing new since 30 Nov 08:44. One job (2007-04_06) has been accepted but stuck for over a day, with 500/502 errors from the CDS.
- The under-ice session is testing gwTemp and under-ice physics across the Wolverine and Gulkana stream cases. Its `modelDecisions.txt` edits and `under_ice/compare.py` are uncommitted and were left alone.

## Next

1. When `calibration_wgms` finishes, pick the added-data trial (discharge, stakes, WGMS G1, WGMS G2). Run `run.sh`'s steps on it: relink `calibration_snow` or add a new link, and rerun. Then replot Fig 11 with the new trial in both the glacier and the temp specs.
2. Run a stream-parameter search pinned at that trial, as `scratch/2026-11-25/stream_kge75.sh`:

   ```
   calibrate.py calibrate lemon_stream_grus --search stream --pin-trial <link>:<n> ...
   ```

   This is not started, because a search on 458 would be thrown away.
3. Decide on the lakes. `bed_lake.py` gives GRU 1 a 0.130 km² lake (sill 559.8 m, 9.3 m deep) and GRU 2 a 0.027 km² lake. The case keeps the observed 0.15 km² chain (open water before 2004), which only `wetland_domain` supports for one HRU. The May warm bias may be lake or snowmelt timing; look at `scalarWetlandFullArea` and lake ice in the rerun.
4. Rewrite the tex paragraph "The lake" (lines ~922–931). Its numbers are still the old default-parameter comparison.
