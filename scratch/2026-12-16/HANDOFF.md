# Dynamic breakup, 16 Dec 2026

Plan: https://claude.ai/artifact/HSQWz6L7VgumsapEBSLpJJ (Dynamic breakup plan). Basins Salcha (15484000) and Matanuska (15284000).

Done
- SUMMA branch `dynamic-breakup` off multi-calib bd6afb95, worktree `../summa_breakup` (real submodules), built in build/cmake_build_mizu.
- `domains/salcha.yaml`, `domains/matanuska.yaml` (not yet committed: commit after the HRU step runs clean).
- Copernicus GLO-30 tiles N64-65 W144-148 and N61-62 W147-150 in data/external/Copernicus_GLO30.
- Disk: superseded Lemon evaluations trimmed (cleanup.md here), about 7.8 GB.

Running
- `setup_glacier_domain.py domains/salcha.yaml --steps nhd surface rasters extend bands upland hrus vegetation zonal` -> data/domain_Salcha/setup.log
- `setup_glacier_domain.py domains/matanuska.yaml --steps nhd` -> data/domain_Matanuska/setup_nhd.log

Next, in order (glacier conda env: PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH)
1. Salcha GRUs: read huc12 layer of shapefiles/nhd.gpkg; GRUs by HUC10 groups (headwaters, North Fork, South Fork, main stem). split_grus.py takes HUC12 codes.
2. `acquire_era5.py 2004-10 2026-09 domains/salcha.yaml domains/matanuska.yaml --source ncar` (needs <dom>_HRUs_elevation.shp), with caffeinate.
3. `acquire_climatology.py` per domain, then `acquire_era5_levels.py`, then the forcing and coldstate steps.
4. Matanuska: surface rasters extend bands upland hrus vegetation zonal (glacier pipeline, 112 glaciers >= 1 km2 in the box).
5. Observations: acquire_observations.py per domain; breakup proxy = last spring day USGS daily flow is flagged 'e' (Salcha 22 springs, 20 Apr-26 May).

Breakup code: the onset test only runs on covers with nSnow == 0 (lakeIceCover.f90:174); Salcha covers will carry snow in late April,
so snow-covered breakup is the first code piece. Output scalarStreamIceRun and take the first spring ice run per reach as the model date
(no new SUMMA variable needed).
