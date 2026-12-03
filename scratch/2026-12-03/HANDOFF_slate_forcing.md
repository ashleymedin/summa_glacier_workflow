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
