# Lemon: reach path up the bed under the ice

The method is described in glacier_forcing_runs.tex, in "The reach follows the modelled ice front". On Wolverine and Gulkana the
reach path now continues above the start front, up the bed's main stem to the glacier's head. SUMMA's `reachDist` therefore
finds ice on the path in every year, so the reach can lengthen as the glacier melts and shorten as it advances.

## Already in the workflow main branch (cc65be2, ef64de2)
- `nhd_reach.py`
  - `bed_stem(c, crs, top, stem_cells=3)`: routes the domain's `domain_<name>_bedrock_elv.tif` with pysheds, and snaps the
    front to the cell of most accumulation within 4 cells.
  - It then climbs by the upstream neighbour of most accumulation until acc < stem_cells, and trims the stem at its cell
    nearest the front.
  - `--bed-only` writes the `reach_bed` layer into `shapefiles/nhd.gpkg`, from the front of the existing `reach` layer.
  - `stream_path(project_dir, crs)` joins `reach_bed` and `reach`.
- `reach_dist.py` (single reach) and `build_cases.py` `stream_domain` (`grow: true`: length = the whole path above `grow_from`)
  both use `stream_path`.

## Lemon needs
1. **lemon_stream** (one reach): it has no `grow: true` yet. Run `nhd_reach.py --bed-only` on domain_LemonCreek, set
   `grow: true` (plus `grow_from` if there is a lake or fan below), rebuild, spin up, rerun.
2. **lemon_stream_grus** (`reach_dist.py --grus`):
   - Each GRU's path comes from `add_stream_grus.gru_line`, which ends at NHD's top, so **no bed stem is added**.
   - For every GRU with a glacier, `bed_stem` from the top of that GRU's line has to be appended, clipped to the GRU's bed
     cells, in both `reach_dist.py --grus` and the per-GRU reach length in `add_stream_grus.reaches`.
   - The lake chain in Thomas Glacier's GRU stays below it.
3. **Rebuild on SUMMA multi-calib b8b58479 or later.**
   - gwTemp airTemp is removed (it has no energy source), and C_ATGW and gwTempWindow are gone.
   - Old parameter files listing those two still run, with a warning.
   - cases.yaml now has `gwTemp: aquiferTemp` for both Lemon stream cases (see the end of this note).
4. **Check Fig 9-style:** at the end of the run the reach should reach the modelled ice. Use `plot_lake_end.py`, which draws
   `stream_path`.

## Results on Wolverine and Gulkana
- Gulkana general's RMSE went from 0.64 to 0.60 K. The others moved by 0.01 K or less, because their gauge records predate the
  retreat.
- Scripts: scratch/2026-12-02/stream_bed/.

## Also on the next SUMMA (branch hyporheic-store, merging into multi-calib after the 4 glacier stream reruns)
- `hyporhTdyn proxy` is gone (it returned lagged reach heat with no store). Use `bedStore`: hypFrac of the reach inflow
  passes through the bed's top layer and back. It costs nothing, and on Wolverine and Gulkana it changes the daily scores by
  0.002 K or less. `hypLag` is ignored with a warning.
- With a bucket aquifer (`bigBuckt`, `bbLatflow`) `gwTemp soilBase` is rejected: the bucket's baseflow left at the soil
  base's temperature without the heat its recharge carried in. `aquiferTemp` is now the default with a bucket.
  `gwMixDepth` is gone.
- cases.yaml is already switched (380a8d5): every proxy is now bedStore, and every soilBase is now aquiferTemp, Lemon included.
  Spin up again: a state written under soilBase has a stale scalarAquiferTemp.
