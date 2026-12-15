# Check: round-16 picks on the stream cases vs the glacier cases (15 Dec 2026)

Reruns: `scratch/2026-12-15/r16_stream/` (run.sh from plan.py; logs `*_r16_*.log`; run.done). Each pick is pinned on its stream case, stream-only parameters at defaults, aligned, summa at multi-calib bd6afb95 (binary 14 Dec 22:24, debt fix). Outputs `<stream case>/<stage-1 folder>_rerun/sample_1_r16_<pick>` ("sample 1" is only a placeholder).

## Scores (objective in each `*_calibration.nc`, WY2006-26 window)
| pick | stream case: discharge NSE / temp RMSE / mass | glacier case, same window (`sample_<n>_aligned`) | glacier case, calibration years (`_aligned_cal`, = finish.log) |
|---|---|---|---|
| Wolverine added 464 | 0.815 / 0.554 / 411.116 | 0.839 / - / 411.116 | 0.840 / 453.4 |
| Gulkana added 434 | 0.799 / 0.688 / 368.5 | 0.778 / - / 365.5 | 0.870 / 328.6 |
| Wolverine general 392 | 0.876 / 0.777 / 391.516 | to read | 0.874 / 362.3 |
| Gulkana general 461 | 0.867 / 0.555 / 568.0 | to read | 0.884 / 740.2 |

## What is already settled
- The earlier "0.84 and 0.87 vs 0.815 and 0.799" compared calibration years (WY2006-15) with the whole window. Like for like, Wolverine added is 0.839 glacier vs 0.815 stream (-0.024) and Gulkana added is 0.778 vs 0.799 (+0.021).
- Wolverine added mass balance is identical on both cases (411.116), so the glacier is unaffected there; Gulkana added differs a little (365.5 vs 368.5).

## To check
1. Read the glacier-case `_aligned` objectives for Wolverine general 392 and Gulkana general 461 (same command as above: `*_calibration.nc` under `<case>_rerun/sample_<n>_aligned/output`) and complete the table.
2. Why discharge moves by 0.02 on the stream cases: stream-case routing (mizuroute.param, reach lengths and width), wetland/lake storage and stream HRUs changing runoff timing, the added stream GRU. Compare daily discharge of `sample_464_aligned` and `sample_1_r16_464` (aligned series, scalar `averageRoutedRunoff`), by season and by year.
3. Gulkana added mass 365.5 vs 368.5: which stream-case input changes the glacier (forcing, HRU areas, attributes.nc, coldState)? `diff` the two `summa_inputs` (localParamInfo/basinParamInfo, modelDecisions, attributes).
4. If the stream-case differences are intended, say so in glacier_forcing_runs.tex where 16 vs 16t are tabulated, so 16 (paper-1 pick, scored on the stream case) and 16t are compared on the same case.
5. Held-out split for 16 is not separate: scores above are the whole window. For calibration vs held-out columns rerun with `--calibration-years` (`--label r16cal`), or split the aligned series at WY2015.

## Results (15 Dec evening)
- **Stream cases score discharge by KGE on the mizuRoute reach** (`metric = "kge"`, `spatial_unit = "reach"`); glacier cases by NSE on GRU routed runoff. Same gauge file and window. The table's stream "NSE" column is KGE, so the earlier gaps were across metrics.
- General stream cases' third target is `wgms_amce`, not `mass_balance`: Wolverine general 391.516 on both cases, Gulkana general 567.887 vs 567.951.
- Like-for-like daily NSE on the same obs (`r16_stream/compare_q.py`), glacier case -> stream case: Wolverine added 464 0.839 -> 0.764, Gulkana added 434 0.778 -> 0.765, Wolverine general 392 0.851 -> 0.841, Gulkana general 461 0.792 -> 0.792. Mean flow equal in every pair; the loss is JJA/SON timing (reach + wetland routing), largest on wolverine_stream_delta (SON SSE 3643 -> 6184).
- Binary ruled out: glacier `_aligned` reruns were summa_r14, stream reruns summa main. All four picks rerun on the glacier case with summa main (`r16_stream/glacier_main.sh`) gave bit-identical objectives to r14; folders deleted after.
- Gulkana added mass 365.5 vs 368.5 is the case: stream case has deepTherml bedrockLyrs (5 bedrock layers, 8 -> 13 soil), gwTemp aquiferTemp, hyporheic bedStore, the fan wetland and its HRU; spun-up basin__GlacierStorage 1221.075 vs 1221.063. Shared-HRU attributes identical on all four pairs.
- Item 4 (tex note) and item 5 (held-out split) not done.

## lemon-t16 (Anvil 22726824) — TIMEOUT at 24 h, 15 Dec 05:25
- All four searches finished (160 trials each, none failed; calibration.nc written 14 Dec ~06:40-07:00).
- Evaluations cut off: front members scored grus_snow base 26/51, tcr 28/84, general base 34/63, tcr 40/80. No evaluation.csv (written only at the end); scores exist only as dict lines in `anvil/logs/eval_<case>_<name>.log`. Finishing needs `calibrate.py evaluate` again (it reruns the whole front) or a parse of the logs.
