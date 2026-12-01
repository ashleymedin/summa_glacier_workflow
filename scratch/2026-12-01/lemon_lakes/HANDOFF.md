# Handoff, 1 Dec 2026 (evening): Lemon lakes, Fig 14, and the spring spike

Follows `scratch/2026-12-01/lemon_stream/HANDOFF.md` (4fb4e34). Paper: `streamtemp/glacier_forcing_runs.tex` (svn, not git).

## Lakes (done)

- The three observed lakes (upper 0.092, Lake Thomas 0.076, lower 0.045 km2) all lie on Thomas Glacier's reach, and all are open at the
  2004 start. The glacier bed cannot give them: off the ice the "bed" is the DEM, which reads the water surface. `bed_lake.py`'s old
  0.130 km2 GRU 1 lake was an artefact (sill 560 m, 18 m above the lower lake's surface).
- `lemon_stream_grus` now has five wetlands (cases.yaml, ad06b49):
  - Thomas: upper -> Lake Thomas -> lower, a series in HRU 1 at their outline areas, 11 m deep, `outlet_depth` fixed at 11 (it was
    searched 7-17 before). The depth has no bathymetry behind it.
  - Bed lakes under the starting ice (`bed_lake.py --under-ice --gru`): below Ptarmigan (HRU 3, 0.027 km2, full by 2026) and at Lemon
    Creek Glacier's tongue (HRU 6, 0.130 km2 basin, 0.023 open in 2026).
- `build_cases.py` takes `wetland:` as a list, with parameters by domain in trialParams.nc. `bed_lake.py --write` keeps an earlier
  lake's mask cells.
- The case is rebuilt (on the new mixed tundra, 2f5163f) and spun up. The one-lake inputs are kept as `summa_inputs_onelake`.
  `lemon_stream` (the single-GRU case) was also rebuilt on the tundra and spun up.

## SUMMA

| Branch | What | State |
|---|---|---|
| wetland-chain | Wetlands in series of any length (deafd88b); white ice flooded before a failed substep kept out of the SWE balance (38c1bbbe) | **Merged** into multi-calib 69083619; changelog one entry (119b3678). Not pushed. |
| stream-width (worktree `summa_width`) | Wetted width `W*min(1,(Q/Q_ref)^b)` for a reach's depth, inflow heat and friction heat (f5efde62, changelog 91dac5da). Basin params `streamWidthExp` (b, default 0 = off) and `streamRefRunoff` (m s-1; Q_ref = it x upstream area). | b=0 bit-identical to multi-calib (Wolverine delta, 2 years). **Not merged.** |

- The white-ice bug: a flood made the layers change, so the substep's restore state was the post-flood snowpack, but `floodSnowSave`
  kept the pre-flood total. A failed substep then lost the flooded snow from the SWE balance (2.66 kg m-2 on 7 Apr 2007 in a Thomas lake).
  It also hit Ptarmigan's reach in the 60-day groundwater test. Any stream or wetland case can meet it.
- Worktree `summa_chain` (branch wetland-chain) can be removed; its binary was used for the runs below.

## Fig 14 (done)

`figs/lemon_end.pdf` from `scratch/2026-12-01/lemon_lakes/plot_lemon_end.py` (12324ed). Panel (b) has every reach (all open their whole
length at the end), the three Thomas lakes, and the two bed lakes with their basins dotted. The caption is extended (backup `.bak25`;
old figure `figs/lemon_end.pdf.bak`). It compiles to 51 pages.

```
python scratch/2026-12-01/lemon_lakes/plot_lemon_end.py <tex>/figs/lemon_end.pdf \
  runs/lemon_general_grus/cheap_adv_rerun/sample_6_aligned:6 runs/lemon_grus_snow/calibration_rerun/sample_458_aligned:458 \
  runs/lemon_stream_grus/calibration_snow_rerun/sample_458_lakes
```

## Spring spike (diagnosed, partly fixed)

Monthly mean water temperature at the gauge, 2018 on (`scratch/2026-12-01/lemon_temp/cycle.py`), trial 458:

| Run | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov |
|---|---|---|---|---|---|---|---|---|
| observed | 1.82 | 2.79 | 3.35 | 3.91 | 4.26 | 4.00 | 3.41 | 1.67 |
| one lake, old tundra (`_grow`) | 2.11 | 4.63 | 4.23 | 4.15 | 4.02 | 3.26 | 2.36 | 1.02 |
| five lakes (`_lakes`) | 1.98 | 4.59 | 4.46 | 4.50 | 4.19 | 3.51 | 2.48 | 1.03 |
| five lakes, wetted width b=0.26 (`_w0.26`) | 2.05 | 4.21 | 4.44 | 4.50 | 4.19 | 3.51 | 2.49 | 1.11 |
| five lakes, wetted width b=0.5 (`_w0.5`) | 2.00 | 3.85 | 4.43 | 4.50 | 4.19 | 3.51 | 2.50 | 1.19 |
| one lake, gwTempWindow 60 d (`_win60`) | 1.95 | 3.78 | 2.61 | 2.87 | 3.31 | 3.23 | 3.09 | 1.74 |
| one lake, gwTemp aquiferTemp (`_aqtemp`) | 2.37 | 4.07 | 2.47 | 2.29 | 2.25 | 2.32 | 2.42 | 1.59 |

The width runs used `summa_inputs_w0.26` and `summa_inputs_w0.5`, copies with the two basin lines added (`run_width.sh`). The 60-day
window is outside the parameter's 2-14 d bounds.

What the heat budget shows (`spring.py`, run `_spring`; by half month):

- The spike is gained on G3's own reach, the 4 km gauge reach. In early May the inflows mix to 1.4 C and the reach leaves at 4.8 C.
  Thomas (3.6 C) and Ptarmigan (1.9 C) arrive cooler than the gauge.
- Groundwater temperature is not the cause: `aquiferTemp` keeps the May spike. It does set summer and autumn. airTemp is needed for
  the summer warmth; the 60-day window gets autumn and winter right.
- Cause 1, the full-width column: the reach was 12.5 m x 4035 m at every flow. At 0.3-1 m3/s the water was 1 cm deep over all of it,
  taking ~120 W m-2 of sun. The wetted width (b=0.5) cuts the surface heat in early May to ~0.7 K: wetFrac 0.33, May 4.6 -> 3.85 C.
- Cause 2, friction heat: ~1 K at every flow. With no `reachOutletElev`, the fall is slope x length = 418 m, so g dz / c_p = 0.98 K.
  It is charged on all of R3's water. Thomas and Ptarmigan water join below R3's head, so they get a little more fall than they make.
  The physics is real (all the fall ends as heat), but at spring flows it is most of what is left of the spike.
- Cause 3, spring flow too low: model 0.36 / 2.7 m3 s-1 in Apr / May against 0.82 / 4.5 observed. The snowmelt is late and small, and
  the heat per unit water goes as 1/Q. In summer the model has 1.3-1.5x the observed flow, of 0 C glacier water.

## Next

1. **Friction heat**: check it against the observations before changing it.
   - Is all of the fall dissipated in the water? Some goes to the bed, and much of it is in steps the 64 m path smooths.
   - Should upstream inflow be charged only from its confluence? `streamTemp.f90` ~l.192, `drop` x `qOut`.
   - A rerun of `_w0.5` with the friction off (or halved) shows how much spring it leaves.
2. Decide b. 0.26 is Leopold & Maddock's at-a-station mean; 0.5 fits Lemon better. It could join the stream search (bounds 0-0.6).
   streamRefRunoff for Lemon is 1.684e-7 m s-1, the gauge's mean (5.39 m3 s-1 over 32 km2).
   - `build_cases.py` cannot yet set basin params from cases.yaml for these two. Add them (as `stream:` keys, written to
     basinParamInfo.txt).
   - Then merge stream-width. Wolverine and Gulkana have the same spring shape, so check them with the width too.
3. Spring snowmelt flow at Lemon is half the observed; look at the low-HRU snow (the parent trial is 458 until `calibration_wgms`).
4. Old handoff items still open:
   - pick the WGMS trial, then replot Fig 11 (the temp panel should be the five-lake run, `458_lakes` or its successor)
   - the pinned stream search
   - rewrite tex "The lake" (~l.922-931) for the five lakes
5. `cycle.py`'s Lemon-tongue lake row averages missing values on days it is closed (area 0); mask those days.
6. Cleanup when done: `runs/lemon_stream_grus/summa_inputs_{onelake,win60,aqtemp,w0.26,w0.5,nogrow,lemon_grus}`, worktree `summa_chain`.

Scripts: `scratch/2026-12-01/lemon_lakes/` (bed_basins.py, regress.sh, run.sh, rerun.sh, plot_lemon_end.py) and
`scratch/2026-12-01/lemon_temp/` (cycle.py, spring.py, width_test.py, run*.sh).
