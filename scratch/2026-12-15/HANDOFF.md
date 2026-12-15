# Handoff, 15 Dec 2026: round design settled (16 and 16t), all searches on Anvil

Plan doc: https://claude.ai/artifact/Jzk2dka7hi8JmNsn9vxmCb (Stream Wetland Temperature Plan; "Round design, final (15 Dec)" and the SWEML/SNOTEL table after paragraph .148104).
Calibrations run on Anvil; the laptop takes short jobs only (until at least 4 Jan).

## 1. Round design (final)
Every basin has a matched pair on the same setup:
- **16**: discharge NSE + one mass/snow target, WY2006-15, domain search 32x15, seeds 42/43.
- **16t**: the same + water-temperature RMSE in one search, `--search stream` (adds pooling, outlet depths), 60x20, seeds 42/43, hydrology masked after WY2015 (`*_to2015.nc`, `onestage/mask_to2015.py`), temperature over the rest of the window.
- No stage 2 (`--pin-trial`), no `flow_low`. Written up in glacier_forcing_runs.tex `\section{Calibration design from round 16: 16 and 16t}` (sec:r16design, after sec:objectives; backup .bak_r16design; compiles).

| basin | 16 | 16t |
|---|---|---|
| Wolverine added / general | paper 1 picks 464 / 392 (glacier.tex) | ws-1stage 22731511 / os-wolverine_general 22751383 |
| Gulkana added / general | paper 1 picks 434 / 461 | os-gulkana 22751384 / os-gulkana_general 22751385 |
| Lemon added / general | r16-lemon 22755069 (lemon_grus_snow, lemon_general_grus; summa_r14) | os-lemon 22751386 (30 h) / os-lemon_general 22751387 |
| Slate added / general | r16-slate 22756796 (slate_*_stream, no temperature target) | os-slate 22751388 / os-slate_general 22756833 |

- 16t temperature windows: Wolverine WY2016-22, Gulkana Feb-Aug 2006 only, Lemon WY2018-22, Slate WY2006-15.
- Paper-1 round 16 details: picks via `scratch/2026-12-15/r16/finish.py` (table4_r16.txt, figs_r16); glacier.tex redone (backups glacier.tex.bak_r15, figs/*.r15.pdf).
- Job files and README: `scratch/2026-12-14/anvil/` ("Round 16 and 16t pairs"). Anvil workflow copy /anvil/scratch/x-avanb/summa_glacier_workflow (jobs in its anvil/ folder). calibrate.py: `--obs mb=` overrides a case's `mb_file` (6755db8).

## 2. Slate snow targets
- Added: SNOTEL 958 SWE at HRU 7 by KGE (summa_r14 / summa_r16t). General: SWEML basin mean by correlation (summa_corr / summa_r16tc). Same in 16 and 16t.
- Why: SWEML matches each station at the station's own cell (45 Alaska SNOTEL stations, r ~0.98; north of 64N ratio 0.8-1.2; 958's cell 175 vs 157 mm Feb-Apr) but the two cells over 96% of Slate stay 180-210 mm in the dry winters 2007/2010/2013/2015 while the gauge's Apr-Jun runoff is 40-86 mm. Elevation doesn't explain it (cells ~759 m vs basin 722 m; model snow flat with height). No single global correction: the error grows with distance from a station. Scripts `scratch/2026-12-15/slate_snow/`, `sweml_fix/`; station data `data/external/SNOTEL_AK` (git-ignored).
- slate-t16 (22726823, 16x10 tests: no flow_low, routing capped at routingGammaScale 1e3-5e4, SWE by correlation, both) is kept running but not used for 16/16t; look at its results when it lands, mainly the routing cap.

## 3. SUMMA changes (multi-calib and develop, not pushed)
- `metric = "corr"` (Pearson r via metrics.f90's `correlation`), checks in test_metrics.f90: multi-calib 4f812b74, a679b268, log b3afbfa2; develop 92e01a94, b91bdb80, log c13e5401.
- test_calibration gulkana_wolverine = round-16 targets (discharge NSE + seasonal mass balance on both basins; GRACE files removed, Gulkana balance file added): multi-calib ff8c11a0, log 113 bd6afb95 (also split entry 112 onto its own line); develop 1443e0d2, log b54e58af. Passes on multi-calib (Wolverine's scores in its 12 trials are poor, NSE -1.8, balance RMSE ~2400 mm; mechanics only). Not run on develop.
- `low_flow` kept as a driver option: generic, documented, used by the Sagehen MODFLOW calibration test. calibrate.py's `flow_low` target and cases.yaml `flow_low:` keys are unused now.
- Anvil builds: summa_r14 (ca7ceb78), summa_corr (+corr 38b78f5f), summa_r16t (+debt fix), summa_r16tc (+debt fix +corr, built 15 Dec).

## 4. Next
1. Write `anvil/fetch.sh`; fetch each pair when its jobs finish.
2. Pick from the merged two-seed fronts (`scratch/2026-12-10/r15/post_merge.py`).
3. Rerun picks over WY2006-26 (`rerun_trials.py`) for held-out hydrology and temperature; rerun 16's picks on the stream cases with stream params at defaults so 16 also has a temperature score (still to confirm with the user).
4. glacier_forcing_runs.tex table: per case 16 | 16t, parameters + NSE, balances/snow, water temperature; 16t value blue (`\moved`, to define; only `\atlim` exists) when it moved >5% of its search range (log scale for ranges >= a decade). Layout template `scratch/2026-12-15/r16/r15_vs_r16.py.unused`.
5. Other glacier_forcing_runs.tex items: streamflow results, Lemon t16 results (lemon-t16 22726824 running), tempCritRain decision.

## 5. Rules
Never push; no Co-Authored-By; changelog for SUMMA code only; comments one line; never edit a running script; bash scripts (zsh word-splitting); never launch stage 2; calibrations on Anvil, laptop short jobs only.
