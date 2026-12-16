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

Update, afternoon
- Salcha: 10 GRUs (one per HUC10), 34 HRUs, basin 5,728 km2; flow, temperature, GRACE, ESA CCI permafrost, SoilGrids organic in.
- NCAR THREDDS is refusing reads server-wide ("max connections reached: 3", even with one worker of ours). `scratch/2026-12-16/era5_until_done.sh salcha Salcha`
  retries up to 150 passes 10 min apart, single levels then pressure levels; progress in data/domain_Salcha/forcing/logs/era5_passes.log.
  Run it for Matanuska once its HRUs exist. Never run two NCAR downloads at once.
- Matanuska: NHD in (second try; WBD timed out once); YAML has an upland: block now; glacier pipeline to HRUs running (data/domain_Matanuska/setup.log).

Update, late afternoon (session summa-e7)
- Matanuska: 7 GRUs, one per HUC10 (grus: in matanuska.yaml, b5bfba0), 27 HRUs; ESA CCI permafrost + SoilGrids organic redone on them.
- Breakup targets: acquire_breakup_dates.py -> data/domain_<basin>/observations/breakup/breakup_dates.csv (USGS winter 'e' run, APRFC ids 372/497 Salcha, 169/168 Matanuska).
  Salcha usgs_ice_end is 1-8 days after APRFC where both exist; Matanuska's 'e' run breaks off mid-winter, so its target stays imagery.
- ERA5: NCAR still HTTP 429. CDS started 15:25, beside the NCAR loop (each skips the other's months):
    acquire_era5.py salcha+matanuska (shared requests) -> forcing/raw_data, log data/domain_Salcha/forcing/logs/era5_cds.log
    acquire_era5_levels.py --source cds per basin -> raw_levels, logs forcing/logs/levels_cds.log
  The YAMLs still say raw_data: raw_data_ncar; switch to raw_data if the CDS finishes first. CDS model levels can queue for days:
  if not done by Thursday evening, restart the same commands on Anvil (no ~/.cdsapirc there yet; job ids are in raw_data/.era5_jobs.json).
- CHELSA cut-outs for both (acquire_climatology.py now falls back to the HRU grid).
- Added data: NRCS SNOTEL/snow courses (scratch/2026-12-16/fetch_nrcs_stations.py) and IEM ASOS daily (PAEI, PAAQ) in observations/stations/.
- ArcticDEM: per-glacier debris strips (acquire_arcticdem.py --series --debris-km2) are too few on Matanuska (1-3 Aug-Sep each,
  none kept on Matanuska Glacier); in data/external/GlacierDEM/ArcticDEM_Matanuska_series, not in the YAML. Use Hugonnet dh/dt for stagnant debris.
- Anvil: scratch/2026-12-16/sync_breakup.sh copied both domains + code; rerun after forcing and cases.

Update, night (offline queue)
- SUMMA dynamic-breakup: 1c7649b4 snow-covered ice run; c229d496 pass-through/jam (new param streamIceJamConc, default 0.3)
  and melt in mixing-only reaches; f62d9bb7 calibration target key breakup_window (days). Logs 9c7d70db, cbb2bf0c, 7249c8ab.
  Worktree binary rebuilt. Bundled stream test bit for bit with all off; balances at round-off with ratio 0 and 0.5.
- Breakup target: variable scalarStreamIceRun, spatial_unit hru (the stream HRU), obs breakup_dates.nc / breakup_day,
  breakup_window e.g. 30, metric mae. Salcha obs written (acquire_breakup_dates.py --target usgs_ice_end).
- Still blocked on ERA5 (23:00: 0 months). CDS single levels cycle submit -> (rejected?) -> resubmit through 2017, nothing written;
  probably the per-user queue shared with Lemon's CDS job (pid 4629). Not touched.

17 Dec 00:20 (summa-b8)
- The user wants CDS over NCAR, and Slate's CDS single levels before Salcha's and Matanuska's. Running: `retry.sh acquire_era5.py ... domains/slate_creek.yaml --jobs 2`
  (log data/domain_SlateCreek/forcing/logs/era5_cds.log). It shares the CDS per-user queue with Lemon's (3 jobs) and Salcha+Matanuska's (3 jobs + levels 2+2), so expect rejections.
  When Slate's raw_data reaches 264, switch slate_creek.yaml raw_data to raw_data and remap.
- ERA5 status tables: breakup plan (Overnight work queue) and the Stream Wetland plan ("ERA5 downloads"); update them each session.
- 00:30, with the user's OK: Salcha+Matanuska CDS single levels stopped (no jobs were queued) so Slate goes first. Restart when Slate's raw_data has 264:
  nohup caffeinate -ims scratch/2026-11-19/retry.sh /Users/amedin/miniconda3/envs/glacier/bin/python ./acquire_era5.py 2004-10 2026-09 domains/salcha.yaml domains/matanuska.yaml --jobs 3 >> data/domain_Salcha/forcing/logs/era5_cds.log 2>&1 &
  Their CDS pressure levels and the NCAR loop still run.

Update, 17 Dec early (figures, session while the user slept)
- glacier_forcing_runs.tex: new section "Salcha and Matanuska: the breakup basins" (sec:breakupbasins) with figs salcha_setup.png,
  matanuska_setup.png, matanuska_proglacial.png, matanuska_end.png (scripts and outputs in scratch/2026-12-17/). Compiles clean.
  Backup: glacier_forcing_runs.tex.bak_breakup.
- Open: elevation-band HRUs make laces in Salcha/Slate (dissected uplands); user doubts them; valley floor/upland split suggested, undecided.
- Matanuska G2 (Matanuska Glacier GRU) has no reach: NHD's Matanuska River starts below the tongue. Fix before its stream case.
- Matanuska imagery: Sentinel-2 2025-09-28 and 2026-08-01 in observations/imagery (check_glacier_imagery.py now runs before the cold state).
- plot_basin_setup.py still has another session's uncommitted Lemon --reach-run-general hunks; mine are committed (ec1d221).

Update, 17 Dec morning (user's asks: valley split on Slate, thin HRU lines, Matanuska lakes, glaciers whole in a GRU, G2 reach)
- split_grus.py: split by HUC, each glacier + advance room goes whole to its majority GRU (15 Matanuska glaciers were split; Matanuska
  Glacier 5.3 km2 in G3/G4). Matanuska rebuilt from bands on (27 HRUs) + permafrost/organic. G2 reach = front to river (264 m);
  no bed stem: the bed DEM does not drain the tongue to its front (nhd_reach.bed_stem would walk up the Matanuska River instead).
- Matanuska lakes: none worth a domain (NHD 10.4 km2 total, 0.16 km2 within 500 m of ice); outwash west of the tongue = possible aufeis fan later.
- make_hrus.py hru_valley {hand, alpine, stream_km2}: HAND from NHD streams draining >= 5 km2. Slate variant domains/slate_creek_valley.yaml
  (data/domain_SlateCreekValley, raw ERA5 linked), case slate_added_stream_valley. Floor 9% of basin at hand 15 m.
- Same-parameter test (r15 pick 406, summa_r16t; scratch/2026-12-17/slate_valley/compare.py): WY2006-15 NSE 0.526 -> 0.550, volume 0.91 -> 1.06,
  Sep 1.81 -> 3.08 (obs 3.30), Oct 0.73 -> 1.63 (obs 1.51) m3/s; water T RMSE 1.88 -> 1.99 K. WY2016-26 NSE 0.437 -> 0.419, T 1.45 -> 1.37 K.
  SNOTEL score 0.74 -> 0.63 (HRU 7 is now the 353 m valley floor). Parameters tuned on bands: a matched search on each is the fair test.
