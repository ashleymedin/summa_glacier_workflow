# Handoff: stream cases, 2 Dec 2026 (afternoon)

Follows `scratch/2026-12-01/HANDOFF_stream_2.md`. The paper is `glacier_forcing_runs.tex` (backup `.bak28` from before today; figure
backups `figs/*.pdf.bak_w`). It compiles cleanly to 52 pages. The plan doc has today's log row, two new Model changes rows (wetted
width; full width under cover) and the Gulkana June task rewritten.

## Done

1. **Fig 9c–d (and Fig 6): the fan is drawn on cells.**
   - The fan is drawn on the 50 m glacier-grid cells the path crosses below the reach, from the fan's head down, until they hold its area. Then their neighbours.
   - The inset zooms onto those cells, as Wolverine's delta in 9a–b.
   - Code: `plot_lake_end.py` `fan_cells`, `inset_box`; `plot_basin_setup.py` uses them. Both captions are updated.
2. **Figs 7e, 7f and 8f range.**
   - The legend room above the data is cut to one row in (e). In (f) the legend is one row placed by matplotlib ("best"), so its range is the data's.
3. **Width keys on all four glacier stream cases.**
   - cases.yaml also has them on `wolverine_general_stream` (0.36 / 2.167e-7) and `gulkana_general_stream` (0.32 / 7.475e-8).
   - All four were rebuilt and spun up on multi-calib 91dac5da's `bin/`, then the figure trials were rerun (`*_delta_width`, `*_fan_width`).
   - **Figs 6–9 are redrawn on them** (`scratch/2026-12-02/stream_width/figs.sh`). Captions and the reach-growth paragraph give the width and the new scores.

| stream RMSE (K) | before (no width) | width, merged code |
|---|---|---|
| Wolverine added 420 | 0.51 / 0.48 | 0.52 / 0.48 (April 0.27 → 1.01 °C, gauge 0.18) |
| Wolverine general 454 | 0.49 / 0.71 | 0.49 / 0.73 |
| Gulkana added 440 | 0.39 | 0.37 |
| Gulkana general 465 | 0.51 | 0.52 |

4. gwTemp airTemp is left as it was, per your note.

## Gulkana's June: the fan's cover is winter ice, and it opens on time only with grounded-cover

- **The cover is mostly winter ice, not snow.**
  - SUMMA freezes a wetland's area while it holds any ice or snow (`wetlandUpdateArea` returns early). The fan cannot shrink below A0 (~42,000 m²), so it locks at that area each October.
  - The winter inflow then freezes over the whole plain, an aufeis: 1.0–1.9 m of "white" ice by May.
  - Halving the fan's snow leaves the ice as thick or thicker.
- **Satellite check of the opening** (`scratch/2026-12-02/fan_snow`, `fan_open.py`): snow-or-ice fraction of a 500 m box on the plain.

| year | Sentinel-2 / Landsat | merged code (width) | grounded + width-cover |
|---|---|---|---|
| 2006 | 92% white 24 May, 35% 8 Jun | 15 Jun | 16 Jun |
| 2017 | 24% 1 Jun, clear 14 Jun | 14 Jul | 1 Jul |
| 2018 | 96% 9 Jun, clear by 4 Jul | 6 Aug | 24 Jun |
| 2019 | clear 4 Jun | 15 Jun | 9 Jun |
| 2024 | 92% 7 Jun, clear 22 Jun | 28 Jul | 20 Jun |
| 2025 | 40% 19 Jun, clear 2 Jul | 8 Aug | 26 Jun |
| 2026 | 83% 19 Jun, clear 2 Jul | 31 Jul | 27 Jun |

- **Merged code keeps the fan shut 3–6 weeks too long** in 2017, 2018 and 2024–26. With grounded-cover the opening is inside the satellite bracket in 7 of 9 years. That is the evidence for merging `grounded-cover`.
- **June is still cold with the right opening** (0.57 against 1.29 °C).
  - In 2006 the plain was still 35% white on 8 June while the gauge was near 1.3 °C.
  - So the warmth comes from open channels across a partly covered fan. SUMMA's wetland is all covered or all open.
  - The real fix is a fractional open-water area on a grounded fan, with the spring inflow running over the cover in channels. It is not built and is too big for one afternoon.
- **Tests** (Gulkana RMSE over Feb–Aug 2006, compare.py; June mean in °C, gauge 1.29):

| run | added | general |
|---|---|---|
| width, merged code | 0.36 (June 0.65) | 0.51 (0.36) |
| + fan snowfall ×0.70 | 0.31 (0.80) | 0.47 (0.41) |
| + fan snowfall ×0.50 | 0.28 (0.88) | 0.44 (0.52) |
| grounded + width-cover (`summa_covers`) | 0.39 (0.57) | 0.50 (0.36) |
| covers + ×0.70 | 0.35 (0.73) | 0.45 (0.45) |
| covers + ×0.50 | 0.31 (0.83) | 0.43 (0.56) |
| covers + A0 10,000 m² | 0.42 (0.50) | 0.51 |

- **What ×0.70 is.** It puts the fan's snowfall on the stake gradient (precipElevGrad 0.0019 m⁻¹) from its HRU's 1322 m down to the fan's 1170 m.
  - SUMMA exempts wetlands from that gradient (0c154554), so it was pinned per run (`--pin frozenPrecipMultip@wetland=0.70`; general 4.78 × 0.70 = 3.35).
  - On merged code it scores well but still opens the fan in mid to late July in 2018 and 2024–26, so it wins 2006 partly for the wrong reason. On the covers build the openings stay in the bracket.
  - ×0.50 (wind scour on top) opens the fan earlier than the imagery allows in late years, so I would not use it.
- **A smaller A0 is worse:** the summer fan shrinks and June does not improve. Dropped.
- **Wolverine on the covers build:** 0.48 K added (April 0.26 °C, gauge 0.18; width-cover takes back the width's April warming) and 0.55 general, as before.
- Comparison Figs 7f and 8f on covers (+ ×0.70 for Gulkana): `scratch/2026-12-02/stream_width/figs_covers/*.png`.

## Your calls

1. **Merge `grounded-cover`** (d4d05938, worktree `summa_grounded`, no changelog line yet). The satellite openings support it.
2. **Merge `width-cover`** (9d24a5df + changelog 563fe2b2, worktree `summa_width`). It fixes Wolverine's April with the width on. It conflicts with nothing: `summa_covers` is the two cherry-picked onto each other, clean.
3. **Fan snowfall on the stake gradient** (×0.70). Either as a pin in the stream cases, or by dropping SUMMA's wetland exemption only for a fan (not a lake). The exemption was made for a reason I did not chase.
4. If 1–3 are yes, redraw Figs 6–9:
   - Use `summa_covers`' runs or a clean multi-calib build: `stream_width/covers.sh` and `covers_p07.sh`.
   - Labels are `420_cov`, `454_cov`, `440_cov_p07` and `465_cov_p07`. Edit `stream_width/figs.sh`'s labels, and the captions' SUMMA hash.

## Still open from before

- Text option numbers (no lake 0.66 / 0.95; Gulkana soilBase 0.44, aquiferTemp 0.69) predate tundra, growth and width.
- The Gulkana June text at line ~188 still says "0.62 to 0.41 K" (older runs).
- summa_test_cases baselines with stream reaches.
- `lemon_stream` (single GRU) still not rebuilt with width (Lemon session's).

## Cleanup when done

- Test run folders:
  - `runs/gulkana_stream/calibration_final_rerun/sample_440_{cov*,scour,grounded_width,fan_width_p0*}`
  - `runs/gulkana_general_stream/calibration_s43_rerun/sample_465_{cov*,scour,grounded_width,fan_width_p0*}`
  - `runs/wolverine_*/…/sample_4*_cov`
- Worktree `summa_covers` (a test build, not a branch).
- Figure backups `figs/*.pdf.bak_w`.

## Rules

Commit locally, never push, no Co-Authored-By. Workflow commits today: 4f03aed, 79df349, e300204 (and this handoff). SUMMA: none.
