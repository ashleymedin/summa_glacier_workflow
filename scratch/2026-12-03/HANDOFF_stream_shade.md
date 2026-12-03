# Handoff: stream shade from maps (3 Dec 2026)

For the coldstream paper. Text is in `glacier_forcing_runs.tex` ("Shade from the maps", "Why the water warms too early").
Nothing is pushed. Commit locally, never push, no Co-Authored-By.

## What exists

- **SUMMA branch `stream-shade`** (worktree `summa_shade`, a700ac5c, unmerged). `streamShadeFrac` (local parameter, 0 by default,
  bit-for-bit at 0) hides that share of a stream HRU's sky: it blocks that share of the sun and radiates at the air temperature in
  its place (`derivforce.f90`). It is based on a53646c9, which is in multi-calib.
- **`stream_shade.py`** (workflow e04e016) computes each reach's value for a multi-GRU domain (`grus:` in the domain YAML, reaches
  from `add_stream_grus.gru_line`). Every `--step` m along the reach, on each bank, the horizon is the steeper of:
  - the terrain out to 3 km (surface DEM);
  - the bank canopy: Meta 1 m canopy height (90th percentile in a 20 m strip beyond the channel edge), weighted by the strip's
    WorldCover tree + shrub share.
  - Shade is the mean of (sin b1 + sin b2)/2 (2-D cosine-weighted sky view). It ignores the sun's path.
  - Output goes to `data/domain_<X>/attributes/stream_shade.json`. A Slate run takes about 8 min: the canopy tiles are read by HTTP
    range requests and WorldCover comes from the Planetary Computer.
- **Slate result:** Myrtle 0.38, upper Slate 0.21, lower Slate 0.38. Mostly terrain (0.13–0.32). Meta canopy p90 is only 0.5–3 m
  and probably reads low (GEDI stops at 51.6° N).
- **Earlier hand test** (trial 35, `scratch/2026-12-01/slate_shade`): water RMSE 2.66 K at shade 0, 2.24 at 0.3, 2.00 at 0.5, 1.80
  at 0.7.

## To do

1. **Merge `stream-shade` into the Slate build.** Merge into `layer-params` (`summa_slate`), then merge `layer-params` into
   `layer-transmissivity` (`summa_layerk`), the same way 01ed6791 went in today.
   - It conflicts in `var_lookup.f90`, `popMetadat.f90`, `get_ixname.f90` and `read_parameter_defaults.f90`, because both sides
     append parameters.
   - Put `streamShadeFrac` at the **end** of `iLook_param` and extend the constructor with the next integer (CLAUDE.md, "Adding an
     iLook variable"). Skipping the constructor gives SIGBUS at start-up.
   - Add a changelog entry. Build `summa_layerk/build/cmake_build_mizu` with the env vars in CLAUDE.md.
   - Later it should merge into multi-calib itself so the glacier stream cases get it too.
2. **Write the values into the cases.** Add a `stream_shade: maps` key to `build_cases.py` that writes each stream HRU's value from
   `stream_shade.json` into `trialParams.nc`. Map GRU k to its stream HRU through `attributes.nc` `hru2gruId` (stream HRUs come after
   the land HRUs). Fixed, not searched.
3. **Extend `stream_shade.py` to the one-GRU glacier domains.** Their reach is the forefield path (`forefield.py`,
   `forefield.json`) or `add_stream_hru.py`'s NHD reach, not `grus:`. Wolverine and Gulkana run through alpine gorges, so the
   terrain term will dominate. Lemon has three GRUs (`lemon_creek_grus.yaml`), so it may work as is.
4. **Rerun.** Slate org_ir 113 (and the `slate_stream_org_pf` start) with the map shade. Use
   `scratch/2026-12-03/slate_c01/rerun_c01.sh` as a template and score with `scratch/2026-12-02/slate_organic/org_scores.py` and
   `scratch/2026-12-03/slate_rise/rise.py`. Then the four glacier stream trials (420, 440, 454, 465) with `pair.sh`-style reruns.
5. **Open:** the early-May gap. The model reach stays at 0 °C under cover while the gauge is open at about 1 °C; this is the same
   cover break-up question as Wolverine's spring jumps (`lakeIceMinThick`, snow on a thin cover).
