# Handoff: Slate Creek added-data forcing (3 Dec 2026)

For the coldstream paper. Text is in `glacier_forcing_runs.tex`: "No rain record has the 2010 summer water" and "ERA5's drizzle".
Nothing is pushed. Commit locally, never push, no Co-Authored-By.

## Stations

- **SNOTEL 958 Coldfoot** (317 m, in HRU 7): daily PRCP in **0.1 inch steps**, so it only sees days over 2.5 mm. It cannot judge
  drizzle. `data/domain_SlateCreek/observations/snotel/coldfoot_958_daily.json`.
- **Bettles airport** (ISD 70174026533, 193 m, 80 km SW): hourly, 0.01 inch. Records 2006-06 to 2011-09 are in
  `data/domain_SlateCreek/observations/stations/193/LVL2` (`acquire_station_weather.py isd`).
- **Chandalar Lake** (578 m, 70 km E, from 2006): too many missing hours to total (`stations/578`).
- **Coldfoot airport** ISD exists only from Sep 2023. Prospect Creek runs to 2008/2025 (not fetched).
- `scratch/2026-12-03/slate_stations/summer_compare.py` (Jun 15–Sep 30 totals) and `wet_share.py` (wet-day shares at matching
  resolution).

## Findings

- **ERA5 summer rain** is 1.3–1.8× both stations. Over 0.25 mm, ERA5 is wet on 0.77 of June/July days against Bettles' 0.42–0.43.
  Over 2.5 mm it is close to SNOTEL (0.40 vs 0.28 Jun, 0.41 vs 0.33 Jul).
- **2010:** no station has extra rain (Bettles 124 mm, SNOTEL 165, ERA5 222). The USGS values are approved.
  - JJAS mean flow rose every year 2007→2010 (1.4, 2.5, 2.9, 3.4 m³/s) with flat rain.
  - The ESA CCI ALT does not deepen over those years, so the likeliest source is upland rain above every gauge.

## Done

- `wet_day_correction.py` (751e6fb): per calendar month, the basin-mean ERA5's driest days are made dry until its wet share matches
  the station's (fitted on 2006–2011). Each HRU's water from those days goes onto that month's remaining wet days, so monthly
  totals are kept per HRU (checked: identical sums).
  - Output: `data/domain_SlateCreek/forcing/SUMMA_input/wet_days_bettles` (git-ignored) with `wet_days.csv`.
- Reruns on it (`scratch/2026-12-03/slate_c01/rerun_wd.sh`): org_ir 113 (`_wd`), 113 on the maps' start (`_pfwd`), kfix 160 (`_wd`),
  with canopy evaporation, transpiration and ground evaporation written.

## Results

Same parameters, ERA5 → Bettles' wet days (all on the 01ed6791 build):

| Run | Q KGE | May–Jun | Jul–Sep | SWE KGE | Water RMSE (K) |
|---|---|---|---|---|---|
| org_ir 113, ice-rich by hand | 0.790 → 0.797 | 0.696 → 0.711 | 0.487 → 0.506 | 0.601 → 0.612 | 2.90 → 2.87 |
| org_ir 113, maps' start (`_pf` → `_pfwd`) | 0.776 → **0.810** | 0.713 → 0.731 | 0.435 → 0.489 | 0.600 → 0.610 | 2.88 → 2.84 |
| kfix 160, dry start | 0.772 → 0.757 | 0.608 → 0.605 | −0.023 → −0.006 | 0.912 → 0.911 | 2.58 → 2.57 |

- On the mat, late-June to August flow rises 0.2–0.5 m³/s (half-month means), from less canopy interception. The maps' start with
  wet days is the best Slate run so far, with no search.
- Water temperature moves by 0.03 K at most, so the spring rise is not a drizzle problem (see `HANDOFF_stream_shade.md`).
- Score with `~/miniconda3/envs/glacier/bin/python scratch/2026-12-02/slate_organic/org_scores.py <case>:<rerun>:<label> ...` and
  `scratch/2026-12-03/slate_rise/rise.py`.

## To do

1. **Amounts and temperature.** The correction so far only redistributes. Next:
   - air temperature to SNOTEL 958's hourly TOBS (fetch hourly from AWDB; `correct_forcing_to_station.py` reads LVL2 hourly files,
     so write SNOTEL into that layout);
   - whether ERA5's summer totals should come down toward the stations' (careful: the valley stations miss the uplands, and CHELSA
     scaling is already in the forcing).
2. **Make it a forcing step (worth it: see Results).** Then search `slate_stream_org_pf` on it, not on raw ERA5. A `forcing:` value in `cases.yaml` such as `wet_days_bettles`. `build_cases.forcing_dir_of` only knows
   `raw` and `station_corrected`.
3. **Upland rain for 2010** (and generally):
   - Added data: SNAP/UAF's WRF downscaling of ERA5 for Alaska (4 km). Check the product, period and access first; I did not
     verify it.
   - General setup: MSWEP v2.8 (global 0.1°, 3-hourly, gauge-merged; free non-commercial registration). Its wet-day statistics
     could replace the station for the general setup.
4. **Bettles is 80 km away and 120 m lower.** Check the frequency correction's sensitivity to the station: Prospect Creek ISD
   (701748) has hourly data to 2025.

---

# Update (3 Dec, evening): temperature tried and dropped; wet days are a forcing step; search running

## Air temperature to SNOTEL 958: not adopted

- **Data and code (6722fdb):**
  - `acquire_station_weather.py snotel 958:AK:SNTL ...` writes AWDB hourly TOBS to `observations/stations/326/LVL2` (WY2005–2026,
    191k h).
  - `correct_forcing_to_station.py --temp-station 326` uses one station alone. Each HRU gets the station's temperature plus the
    forcing's own hourly difference between the HRU and 326 m, so ERA5's inversions are kept.
  - The station sits below every HRU (lowest 352 m), so the forcing at 326 m is extrapolated.
- **ERA5 minus Coldfoot:** −1.0 to −1.7 K Mar–May, +0.8 K Aug–Sep, and 3–5 K too cold on winter hours with precipitation.
  Corrected spring bias stays within ±0.7 K every year. Hourly RMSE barely moves (5.8 → 5.7 K; winter cold-pool swings of 8–9 K).
  Check script: `slate_stations/temp_check.py`.
- **Reruns** (same parameters, `slate_c01/rerun_wdt.sh`, labels `wdt`/`pfwdt`): worse everywhere.
  - maps' start: Q 0.810 → 0.755, SWE 0.610 → 0.512, water RMSE 2.84 → 2.99.
  - org_ir: Q 0.797 → 0.774.
  - kfix: Q 0.757 → 0.744.
  - Melt comes earlier (early-May Qsim 3.6 → 5.0 against 2.1 observed).
  - SWE at the SNOTEL itself fits worse on the station's own temperature. Either the parameters make up for a cold spring, or
    TOBS reads warm in spring (unventilated shield over snow; the network's sensor-change bias). Neither is checked.
- **Summer only** (offsets in Jun–Sep, `slate_pfwd/summer_temp.py`, label `pfwdts`, maps' start with map shade):
  - Q 0.810 → 0.801, Jul–Sep 0.490 → 0.475, water RMSE 2.37 → 2.42.
  - June's offset is positive (+0.2 dry, +0.9 wet), which warms the June water that is already too warm.
- Both forcing copies are deleted (recreatable with the scripts).

## Wet days as a forcing step (961acb7)

- `cases.yaml forcing:` may name any folder under `forcing/SUMMA_input`. Only `station_corrected` gets the corrected-amount
  handling in `build_cases.py` and in `calibrate.py`'s `tie_open_water`; other folders are treated as raw ERA5.
- `wet_day_correction.py` copies `remap.csv` (build_cases needs its lapse rate).
- `wet_days_bettles` is now built from the domain's 9-HRU forcing, not the case's 12, so the stream HRUs are added by
  build_cases. Monthly totals are identical; everything but `pptrate` matches raw.
- New case `slate_stream_org_pfwd` (= `slate_stream_org_pf` on `wet_days_bettles`). Its inputs match org_pf apart from
  `streamShadeFrac`, which org_pf predates.
- **Reference:** org_ir 113 on its inputs (label `pfwd2`) gives Q 0.810, May–Jun 0.730, Jul–Sep 0.490, SWE 0.610, and water
  RMSE **2.37** K (the map shade; 2.84 without it).
- README mentions both scripts.

## Running

- `slate_pfwd/search.sh`: `calibrate.py calibrate slate_stream_org_pfwd --search domain --population 16 --generations 10
  --ranks 4 --seed 42 --cal-end 2011-12-31 --name mc_pfwd --targets discharge snotel_swe`. These are the same settings as
  `mc_org_ir` (about 1.5 h then; slower under today's load). Build `summa_layerk` 5f7e1154.
  - Log: `slate_pfwd/search.log`.
  - Output: `runs/slate_stream_org_pfwd/mc_pfwd/output/slate_stream_org_pfwd_run0001_calibration.nc`.

## Next

1. When `mc_pfwd` finishes, pick the best Q and a balanced SWE trial. Rerun them with every target:
   `../2026-12-02/slate_organic/rerun_best.sh slate_stream_org_pfwd mc_pfwd <samples>`. Then score with `org_scores.py`
   and `slate_rise/rise.py`, and compare with 113 `pfwd2` above. Does the front still trade SWE for discharge as sharply as
   mc_org_ir's (113: frozenPrecipMultip 1.2, SWE 0.60)?
2. Temperature: only return to it if the SNOTEL spring warm bias can be ruled out (compare TOBS with Bettles' and Chandalar's
   aspirated airport sensors on clear spring days), or if the new search's front wants a warmer spring.
3. Unchanged from above: whether ERA5's summer totals should come down; upland rain for 2010 (SNAP WRF, MSWEP); Prospect Creek
   for the wet-day sensitivity.
- Disk: `runs/slate_stream_org_ir/mc_org_ir_rerun/sample_113_{wdt,pfwdt,pfwdts}` and `runs/slate_stream_kfix/mc_kfix_rerun/sample_160_wdt`
  can go once this is read.
