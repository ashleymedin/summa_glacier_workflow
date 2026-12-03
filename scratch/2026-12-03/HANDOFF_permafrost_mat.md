# Handoff: permafrost and organic-mat setup for the stream cases (3 Dec 2026)

For the coldstream paper (new work there). Text is in `glacier_forcing_runs.tex`, after Figure `slate_best`: "The missing August
water", "Where the mat and the ice could come from", "The ground-ice map", "The permafrost start from the maps", Figure
`slate_permafrost`, "A borehole", "The stream cases of the other basins". Nothing is pushed. Commit locally, never push, no
Co-Authored-By.

## Builds

- Slate: `summa_layerk` (branch `layer-transmissivity` 7e442eb2 = multi-calib 01ed6791 + `layer-params` + `layer-transmissivity`),
  built in `build/cmake_build_mizu`. `summa_slate` (`layer-params`) is 1c2ec32f. The 01ed6791 merge moved the Slate scores by 0.002
  or less (`sample_*_c01` against the old reruns), so the old trials stand.
- Glacier stream cases: `summa_r11` (detached at 01ed6791).

## Workflow pieces (commits b0bdcfa, 08d2557)

- `acquire_permafrost.py <data/domain_X>`:
  - ESA CCI Permafrost v5 is read by byte range from CEDA (no login, about 3 min a year; CEDA sometimes times out, and the script
    retries).
  - Jorgenson et al. (2008) comes from `data/external/Jorgenson2008_permafrost` (git-ignored; README has the source and the
    certificate note).
  - It writes `attributes/permafrost/esacci_permafrost.nc` and `hru_permafrost.csv`, which has per upland HRU: ESA CCI cover, PFR,
    ALT, GST..T10m, and Jorgenson's ice, extent and texture.
  - Done for Slate, Gulkana(+general), Wolverine(+general), Lemon(+grus, general_grus). Same-box domains reuse the `.nc`.
- `acquire_soil_organic.py`: SoilGrids SOC, OCD and BDOD per HRU and depth, with organic fraction and mat depth. Done for Slate
  only.
- `soil_permafrost.py <inputs> <table> --source cci|jorgenson [--frac 0.9] [--state coldState_cold.nc]`:
  - Temperatures come from the ESA CCI profile wherever ESA CCI covers at least half the HRU.
  - Permafrost HRUs are ice-saturated below the ESA CCI ALT.
  - Stream HRUs take their GRU's cell-weighted values.
  - Driven by the `build_cases.py` key `permafrost:` (+ `permafrost_frac`).
- `cases.yaml`: `permafrost: jorgenson` on `wolverine_stream_delta`, `gulkana_stream` and `lemon_stream_grus`;
  `permafrost: cci` on `wolverine_general_stream` and `gulkana_general_stream`; new `slate_stream_org_pf` (= org + maps).
  - The glacier cases were **not** rebuilt with build_cases, because another session's uncommitted edits are in
    `runs/gulkana_stream` etc.
  - Instead `soil_permafrost.py --state coldState_cold.nc` was applied, then `spinup.py` (scratch/2026-12-03/stream_permafrost/pair.sh).
  - Each case keeps `summa_inputs_prepf` (the inputs before) and `summa_inputs_c01` (the baseline spun on 01ed6791).
  - `summa_inputs` is now the permafrost start, spun. Delete `summa_inputs_prepf` once the results are accepted (disk).

## Results

Scores from `stream_permafrost/pair_scores.py <case>:<rerun>:<trial>` (the driver's objectives; old start → maps' start):

| Case, trial | Q KGE | Water RMSE (K) | MB RMSE (mm) |
|---|---|---|---|
| Wolverine added (420) | 0.795 → 0.795 | 0.61 → 0.61 | 400 → 400 |
| Wolverine general (454) | 0.824 → 0.824 | 0.58 → 0.58 | – |
| Gulkana added (440) | 0.585 → 0.586 | – | 467 → 467 |
| Gulkana general (465) | 0.802 → 0.802 | 0.66 → 0.67 | – |
| Slate org_ir 113 (rerun, no spin-up) | 0.790 → 0.776 | 2.90 → 2.88 | – |

- **Wolverine:** no permafrost on the maps, so only the start temperatures change and the spin-up removes them.
- **Gulkana: the spin-up erases the permafrost.** `spinup.py`'s one year from the cold state (WY2005) thaws HRU 1 to the bottom:
  +12 °C at the surface and +2.9 °C at 4 m in late July. The spun state is the same from either start (+1 to +4 °C down to 13 m), and
  the 21-year run stays at +0.5 to +3.5 °C all year against ESA CCI's −0.8 to −1.5 °C. Under the winter snow the soil only reaches
  −0.3 °C.
  - Also: `soil_permafrost.py` set the frozen head only on the 2.5–4 m layer (ALT 2.5 m, 8 cold-state layers). The bedrock layers
    come from SUMMA's start-up, not from the map.
- **Slate keeps its permafrost** (the pf reruns thaw to 1.5 m every year), and with Bettles' wet days the maps' start is the best
  Slate run (KGE 0.810, `HANDOFF_slate_forcing.md`).

## Decisions made (check with the user if unsure)

- Jorgenson's ice classes are **excess** ice (beyond the pores): High > 40 %, Moderate 10–40 %, Low < 10 % by volume, top 5 m of
  permafrost. So even "Low" (all of Slate's mountains) is ice-saturated pores, and the rule does not use the ice class. SUMMA cannot
  hold excess ice.
- The active layer keeps the cold state's dry head. Only layers whose top is below the ESA CCI ALT are made ice-saturated.

## To do

0. **Gulkana's warm ground** (needed before the permafrost key means anything there):
   - **Cause found (3 Dec):** the upland snow, not the spin-up. HRU 1's upland gets 1.9 m/yr of snowfall (440, frozenPrecipMultip
     @upland 2.55; 465 general 2.2 m/yr), carries 1.3–2.7 m max SWE and melts out 24 June – 23 July. January GST stays at
     −0.5 to +1 °C under the pack, and July reaches +8 to +15 °C. The mean GST is +1 to +4 °C every year.
     `scratch/2026-12-03/gulkana_warm/`. **This waits on the precipMultip pair** (`HANDOFF_precip_multiplier.md`); if the pair is
     adopted, check GST again on the round-12 stream reruns. The checks below are kept for that point.
     - MODIS (HRU 1, WY2006–2012) puts the model's melt-out date within about a week in most years. So the warm ground
       comes from the winter insulation of a 1.5–2.5 m pack more than from late snow. Nothing measures snow depth at
       1300 m. The 1480 m station has no depth sensor.
   - Compare the model's ground surface temperature (HRU 1, `mLayerTemp` top layer in `sample_440_pf/output/*_day.nc`) with ESA
     CCI's GST (in `data/domain_Gulkana/attributes/permafrost/esacci_permafrost.nc`), by year.
   - Check the snow's insulation (snow depth against any station, `snowThermCond`) and the summer ground heat flux.
   - **Also check the general setup's start ice along the path (user, 3 Dec).** On the general domain the reach runs up the bed into a
     hole in the Millan bed below the RGI outline. That hole holds 100–130 m of ice (surface about 1269 m, below the 1333 m bed of the
     cell downstream), and its lowest ice never melts: the reach is 851 m at both the start and the end of the 21 years. The general
     start ice (16.8 km²) also runs about 1.5 km further down the path than the RGI outline, through the "room to advance" area.
     - Figure 6 draws the RGI outline, not this ice.
     - Figure 6c used to show a reach that never reached the glacier. That was real in the `_fan_width` runs (the NHD path stopped at
       194 m, below the ice), and is fixed since 7f9a916 (the path up the bed). Figures 6 and 9 are now redrawn from the `_bed` runs
       (`fig_reach/figs.sh`).
   - **Figures 7–8 and their text are still on `gwTemp soilBase` + `proxy`.** The cases are now `aquiferTemp` + `bedStore` (380a8d5),
     and on the current inputs (01ed6791, maps' start, `sample_*_pfa` / `_pf`) the water RMSE is:
     - Wolverine added 0.59 / 0.61 K, general 0.56 / 0.66 K;
     - Gulkana added 0.64 K, general 0.67 K (the text has 0.37 and 0.52).

     Redrawing 7–8 means rewriting that prose (fan melt dates, snow depths, scores). To draw
     them, run `scratch/2026-12-02/stream_bed/figs.sh` with labels `420_pfa`, `454_pf`, `440_pfa`, `465_pf`. See `HANDOFF_conservation.md` in `scratch/2026-12-02`.
   - A longer spin-up won't help if the ground climate is warm. A bottom boundary held at ESA CCI's T10m is not energy-conserving,
     so don't add one.
1. **Search on `slate_stream_org_pf`.** Trial 113 was fitted to org_ir's start.
   - Copy `scratch/2026-12-02/slate_organic/search_org_ir.sh` with the case name changed. Use `--cal-end 2011-12-31` and the same
     search_add, and `summa_layerk`.
   - Optionally add an active-layer constraint: max thaw near the ESA CCI ALT (0.8–1.0 m at Slate).
2. **Read the Coldfoot borehole** (`data/domain_SlateCreek/observations/permafrost_borehole/*.xls`, UAF US29, 2006–2013 downloaded,
   to 2022 on https://permafrost.gi.alaska.edu/site/cf1).
   - This needs `xlrd`, which is not in the glacier env. The user must approve `pip install xlrd`, or convert the files in Excel.
   - Compare the measured ALT and the ground profile against ESA CCI and the model (HRU 7, `mLayerTemp` in the c01/pf reruns).
3. **Organic fraction by layer** in place of the 0.25 m peat step: blend peat and mineral values by SoilGrids' organic fraction,
   as CLM does (Lawrence and Slater 2008: porosity, conductivity, b, thermal), in `organic_layer.py` (`--from-soilgrids`).
   - Slate f_om is 0.76–0.83 (0–5 cm), 0.44–0.51 (5–15), 0.36–0.40 (15–30). Then run `acquire_soil_organic.py` on the other basins.
4. **The general setup's ground ice:** the Brown et al. (1997) circum-Arctic map (NSIDC GGD318) needs an Earthdata login. Ask the
   user.
5. **Glacier stream cases:** once the pf reruns are accepted, rebuild them properly with build_cases (after the other session
   commits its edits), so the `permafrost` key is applied by the build.
