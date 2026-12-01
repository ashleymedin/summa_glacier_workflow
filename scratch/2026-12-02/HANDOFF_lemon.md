# Handoff, 2 Dec 2026 (overnight): wetted width, Thomas lake depths, Lemon figures

Follows `scratch/2026-12-01/lemon_lakes/HANDOFF.md`. Paper: `streamtemp/glacier_forcing_runs.tex` (svn, not committed). Backups: `.bak26`, `figs/lemon_end.pdf.bak2`,
`figs/lemon_best.pdf.bak2`, `figs/lemon_setup_streams.pdf.bak2`; `references.bib` gained `huggel2002` and `leopold1953`. It compiles to 52 pages.

## Answers to your questions

| Question | Answer |
|---|---|
| Width exponent: calibrate or physical? | **Physical, from each gauge.** USGS channel measurements give width and discharge at every gauging. Open water since 2000: **Lemon 0.27 ± 0.03** (122), Wolverine 0.36 ± 0.06, Gulkana (Phelan) 0.32 ± 0.02, Slate 0.32 ± 0.03. Fixed, not searched. Lemon's own data do not support 0.5. |
| Merge stream-width? | **Merged.** Local multi-calib fast-forwarded to 91dac5da; `bin/` rebuilt (cmake_build_mizu). Not pushed. With b = 0 it reproduces the figure runs exactly. |
| Check Wolverine, Gulkana, Slate? | **Done.** Table below. |
| Thomas lake depths? | **Glacial-lake area-depth relation (Huggel et al. 2002), 0.104 A^0.42:** 12.6, 11.7, 9.4 m. The bank-slope method (`scratch/2026-11-24/lemon_lake_depth.py`, 2 m DEM, lower-quartile slope) gives 14.1, 9.9, 6.9 m. There is no published bathymetry. Against 11 m everywhere, the gauge's monthly means move by 0.01 K or less. |
| Figs 10 and 11 need redraws? | **Fig 10 redrawn:** panels g and h now come from the five-lake, wetted-width run (`458_width`); caption updated. Fig 11 (Slate) belongs to the Slate session. It is still trial 35 of the 4-year search; redraw it when they settle the 6-year `mc_added_full` trial. |
| Fig 14 reach length | Already the modelled end length: `plot_lemon_end.py` uses SUMMA's `reachOpenFraction` rule (up to the lowest reach cell holding ice). Every reach is fully open by 30 Sep 2026; the caption now says how it is drawn. Redrawn on `458_width`. |
| Fig 14 "bed basin a lake can fill" | It was the bed's closed hollow under Lemon Creek Glacier's tongue (0.130 km²). Only the part the ice has left holds water (0.023 km² in 2026), so the dotted outline ran under the glacier. **Removed:** each bed lake is now drawn only on its basin's ice-free cells, lowest first. |
| Fig 12 (start length, no yellow rings) | **Redrawn.** No rings (summa-6b removed them in 6b3dfbf). Panel b draws each reach as open at the start of `458_width`; see "Fig 12" below. |

## Wetted width on every added-data stream case

Water-temperature RMSE at the gauge (K). Trials are the figure trials; `scratch/2026-12-02/width_basins/compare.py` scores the runs.

| Basin (trial) | b = 0 | gauge b | gauge b, full width under snow/ice (`width-cover`) |
|---|---|---|---|
| Wolverine (420) | 0.49 | 0.51 | **0.47** |
| Gulkana (440) | 0.38 | **0.34** | 0.38 |
| Slate (147) | 2.83 | 2.82 | not run |
| Lemon (458) | 1.10 | 0.97 | **0.94** |

- **Wolverine April:** with b on it warms from 0.11 to 1.00 C (gauge 0.18).
  - At 0.1-0.9 m³ s⁻¹ the wetted strip is 0.2-0.5 of the reach. Friction heat per m² rises by 1/wetFrac and melts the snow over the strip.
  - The open strip then takes ~100 W m⁻² of net radiation (~23 under snow).
  - A real channel at that flow is under a snow bridge or shaded by the walls of its slot.
- **SUMMA branch `width-cover`** (worktree `summa_width`, 9d24a5df, changelog line 563fe2b2, **not merged**): while snow or lake ice covers the reach, the reach keeps its full width at the same water volume.
  - It wins at Wolverine and Lemon but takes back Gulkana's June gain. Lemon's winter also cools again: Jan 0.30 -> 0.10 C, gauge 0.42.
  - **Your call: merge it or not.** The paper text and the figures use the merged version without it.
- **Slate:** June cools 0.4 K, Aug-Sep warm 0.3-1 K. The summer bias is the missing late-summer flow, not the width.
- **Lemon May** is still 4.19 C against 2.79 observed. Two causes remain:
  1. **Friction:** 0.98 K from the 418 m fall. The physics is right. Thomas and Ptarmigan water joins near R3's head, so it is overcharged very little. **Kept as is.**
  2. **Late melt:** the model's April flow is ~0.2 m³ s⁻¹ in every year (gauge 0.4-1.0), May about half the gauge's, June 1.2-1.6x. The melt is late in every year, a parent-trial (`lemon_grus_snow`) issue for the WGMS recalibration.
- Each gauge section's width at its mean flow, from the same fits: Wolverine 15.3, Gulkana 9.3, Lemon 15.9, Slate 10.5 m. The model reaches are 5, 3.5, 12.5 and 7-14 m. These could replace the guessed reach widths (stream handoff open item 3), but a gauge section is not the whole reach.

## Workflow (git, all committed: ed88d5e, 80546df, 9a7aeda)

- `build_cases.py`: case keys `width_exp`, `ref_runoff` go to basinParamInfo.txt as streamWidthExp/streamRefRunoff.
  - `set_param_line` now writes values under 1e-3 in e-format; they were printing as 0.000000.
- `cases.yaml`: the width keys are on `lemon_stream_grus`, `lemon_stream`, `wolverine_stream_delta`, `gulkana_stream` and `slate_stream_short`.
  - **Not** on the two `*_general_stream` cases; the Wolverine/Gulkana session (summa-6b) owns them. Its values would be Wolverine 0.36 / 2.167e-7, Gulkana 0.32 / 7.475e-8.
  - That session rebuilt `wolverine_stream_delta` and `gulkana_stream` tonight with `grow: true` from a copy of cases.yaml **without** the width keys. Their current inputs are therefore width-off; a rebuild from cases.yaml turns the width on.
- `lemon_stream_grus` rebuilt (width on, new depths) and spun up on multi-calib 91dac5da; run `calibration_snow_rerun/sample_458_width`.
  - `lemon_stream` (single GRU) has the keys in the yaml but was not rebuilt.
- Q_ref (gauge mean / USGS drainage area, m s⁻¹): Wolverine 2.167e-7 (seasonal record, so high), Gulkana 7.475e-8, Lemon 1.692e-7, Slate 1.207e-8.
- Item 5 of the last handoff is done: `cycle.py` leaves out a closed lake's days.
- Data: `data/external/usgs_measurements/ch_<site>.json` (gitignored). The fetch URL is in `fit_b.py`; the legacy NWIS measurements page no longer exists.

Scripts: `scratch/2026-12-02/{width_exp,lake_depth,lemon_width,width_basins,width_cover}/`.

## Fig 12

- `plot_basin_setup.py --reach-run RUN` (e49a9e6): on the added-data panel, each GRU's reach is drawn as open in the run's start state
  (`state/*restart*.nc`), by SUMMA's reachOpenFraction rule. Start fractions: R1 1.00, R2 (Ptarmigan) 0.83, R3 0.97.
- Panel a (general) has no stream case, so its reaches still run to the top of their paths; the caption says so.
- Fig 13 (`lemon_proglacial`) still has yellow rings. There they mark the imaged recent ice edges, so I left them; say if they should go too.
- Command:
  `python plot_basin_setup.py <tex>/figs/lemon_setup_streams.pdf --basins lemon_creek --streams --stations --reaches --glaciers --split --reach-run runs/lemon_stream_grus/calibration_snow_rerun/sample_458_width`

## Next

1. Decide on `width-cover`.
2. Fix Lemon's late spring melt in the parent (WGMS recalibration), then rerun the stream case on that trial and redraw Figs 10 and 14.
3. Rebuild `lemon_stream` (single GRU) with the width if it is still used.
4. Still open from before: the pinned stream search; Fig 11 when Slate settles.
5. Cleanup: `runs/*/summa_inputs_wb*`; `runs/lemon_stream_grus/summa_inputs_{onelake,win60,aqtemp,w0.26,w0.5,nogrow,lemon_grus}`; worktree `summa_chain`.
