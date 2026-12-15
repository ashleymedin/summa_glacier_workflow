# Handoff, 15 Dec 2026 (round 16 done, one-stage temperature searches on Anvil)

Plan doc: https://claude.ai/artifact/Jzk2dka7hi8JmNsn9vxmCb (Stream Wetland Temperature Plan; paragraphs .145744, .146683, .148104 updated today).

## 1. Decisions
- **No stage 2.** The pinned stream-only search (`--pin-trial`) is dropped; it gave bad stream temperature. Older handoffs/plan lines about stage 2 are superseded.
- The comparison for the next paper: **round 16 without water temperature** (glacier.tex picks) vs **round 16 with water temperature as a third target in one search** ("16t").
- Laptop is out after Fri 18 Dec morning; Anvil carries on.

## 2. Round 16 (paper 1) — finished, glacier.tex redone
- Balanced picks: Wolverine general 392 (`calibration_r15_noflow`), Gulkana general 461 (`calibration_r16`), Wolverine added 464 (`calibration_r16`), Gulkana added 434 (`calibration_r16_s43`).
- `scratch/2026-12-15/r16/finish.py` → `table4_r16.txt`, `figs_r16/{wolverine_best,gulkana_best,glacier_end}.pdf`.
- glacier.tex: Table 4, figures, multiplier comments and TODO updated; compiles. Backups: `glacier.tex.bak_r15`, `figs/*.r15.pdf`.
- `r16/r15_vs_r16.py.unused` + `tab_r15r16_rows.tex`: a wrong r15-vs-r16 table, kept only as a layout template (params with range position, `\atlim`/`\moved` cells, scores).

## 3. One-stage searches with temperature (Anvil, all pending at handoff)
All `summa_r16t`, `--search stream`, 60×20, seeds 42+43, DISCHARGE_METRIC=nse. Hydrology scored WY2006–15 through `*_to2015.nc` obs (NaN after 2015-09-30, made by `onestage/mask_to2015.py`); temperature over the rest of the calibration window.

| case | job | temperature window | storage/snow target |
|---|---|---|---|
| Wolverine added | ws-1stage 22731511 | WY2016–22 | stakes |
| Wolverine general | os-wolverine_general 22751383 | WY2016–22 | WGMS geodetic |
| Gulkana added | os-gulkana 22751384 | Feb–Aug 2006 only | stakes |
| Gulkana general | os-gulkana_general 22751385 | Feb–Aug 2006 only | WGMS geodetic |
| Lemon added (30 h) | os-lemon 22751386 | WY2018–22 | stakes + per-glacier WGMS |
| Lemon general | os-lemon_general 22751387 | WY2018–22 | WGMS + per-glacier |
| Slate added | os-slate 22751388 | WY2006–15 | SNOTEL 958 SWE, KGE |
| Slate general | os-slate_general 22751389 | WY2006–15 | SWEML basin SWE, KGE |

- Slate has no glacier and no GRACE target: its third target is SWE (`snotel_swe` at HRU 7 / `sweml_swe` domain), metric `SWE_METRIC`, default KGE (jobs pass `-`).
- **os-slate and os-slate_general are HELD** (`scontrol release` to start). As submitted they score SWE by KGE, whose bias term pulls snow toward SWEML's 1.8x-SNOTEL amount (14 Dec handoff, "SWEML vs SNOTEL"). The KGE-vs-correlation test (slate-t16 22726823) has not started yet, and the comparable-snow-targets TODO is undone. The corr metric is only in summa_corr (branch corr-metric), not summa_r16t: a correlation run needs r16t + corr built. Decide the metric, then release or cancel/resubmit.
- Lemon runs on its current setup although the tempCritRain test evaluations were not finished (user approved).
- Job files `scratch/2026-12-14/anvil/onestage_*.jobs`; README section "One-stage on every stream case (15 Dec)".
- calibrate.py: `--obs mb=` now overrides a case's `mb_file` (6755db8).

### Slate snow targets made comparable? (scratch/2026-12-15/slate_snow/)
- `elevations.py`: SWEML's 3 cells, weighted as the target weights them, average ~759 m vs the basin's 722 m. Elevation does not explain SWEML's extra snow.
- `swe_by_hru.py` (r15 stage-2 reruns, domains area-weighted, WY2006-15): the model's HRU 7 (435 m) holds slightly MORE than the basin mean (Feb-Apr 98 vs 89 mm added, 143 vs 126 general). Observed SWEML basin / SNOTEL = 1.5 (203 vs 133 mm). Lapsing to the 326 m station lowers the model's snow, widening the gap.
- So the two products disagree on amount by ~1.7x after the elevation adjustment; making them comparable by elevation is not possible. KGE (bias and variability terms) on either imposes that product's amount. The driver's domain mean already weights wetland domains (simulated_series.f90).

## 4. Next
1. Write `anvil/fetch.sh`; fetch calibration folders when jobs finish.
2. Pick from merged two-seed fronts (`scratch/2026-12-10/r15/post_merge.py`).
3. Rerun picks over WY2006–26 (`rerun_trials.py`) for held-out hydrology and temperature.
4. Table in coldstream/streamtemp/glacier_forcing_runs.tex: per case two sub-columns (r16 without temp | r16 with temp), parameters + NSE, balances, water temperature; with-temp value blue when it moved >5% of its search range (log scale for ranges ≥ a decade, as `\atlim`). Define `\moved` (only `\atlim` exists, line 19).
5. Open question to user: rerun pick 464 on `wolverine_stream_delta` with stream params at defaults so the without-temp column has a temperature score.
6. Other glacier_forcing_runs.tex items: streamflow results, Slate/Lemon t16 tests, tempCritRain decision.

## 5. Rules
Never push; no Co-Authored-By; changelog only for SUMMA code; comments one line; never edit a running script; bash scripts (zsh word-splitting); never launch stage 2.
