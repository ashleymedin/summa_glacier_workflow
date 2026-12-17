# Glacier calibrations on Anvil (from 14 Dec 2026)

- Code/inputs: `sync.sh` copies the workflow code, case inputs, observations and SUMMA forcing to `/anvil/scratch/x-avanb/summa_glacier_workflow` (forcing_path.txt rewritten). Rerun it after local input changes; copy a calibration's `output/*.nc` and `config.toml` before rerunning trials of it there.
- SUMMA: `~/models/summa_r14` = ca7ceb78 (round 15/16 binary); `~/models/summa_corr` = ca7ceb78 + corr metric (branch corr-metric, 38b78f5f, local worktree summa_corr). Built with the Sagehen modules (`env.anvil.bash`).
- Python: conda env `/anvil/scratch/x-avanb/envs/glacier`.
- Check: trial 392 of wolverine_general calibration_r15_noflow reruns to NSE 0.8507788, wgms_amce 391.515968 (laptop the same).
- `batch.slurm JOBS RANKS`: every search in a jobs file at once, then evaluations. Account ees250064. `sbatch -J NAME --partition=wholenode --ntasks=128 batch.slurm tests_slate.jobs 16`.
- 14 Dec: slate-t16 (22726823, 8 searches) and lemon-t16 (22726824, 4 searches), 16 x 10, seed 42, no flow_low. Logs in `anvil/logs` on Anvil.

## One-stage A/B (Wolverine added)
`DISCHARGE_METRIC=nse sbatch -J ws-1stage --partition=wholenode --ntasks=122 batch.slurm onestage_wolverine.jobs 61`
Two seeds of 60 x 20 on wolverine_stream_delta with `--search stream` (domain + pooling), targets discharge, mass_balance, stream_temperature over WY2006-22.
`--obs` swaps in discharge and stake files masked after WY2015 (`*_to2015.nc`), so hydrology is fit on WY2006-15 and temperature on WY2016-22, as in the two stages.
Its own evaluation scores WY2023-26; hydrology held out WY2016-26 needs rerun_trials.py on the pick. The comparison is round 16 stage 1 pick + its stage 2 on wolverine_stream_delta.

## One-stage on every stream case (15 Dec)
Same design as ws-1stage, one job per case (`onestage_<case>.jobs`, 2 seeds of 60 x 20 on 61 ranks, summa_r16t, DISCHARGE_METRIC=nse): os-wolverine_general 22751383, os-gulkana 22751384, os-gulkana_general 22751385, os-lemon 22751386 (30 h), os-lemon_general 22751387, os-slate 22751388, os-slate_general 22751389.
Hydrology masked after WY2015 (`*_to2015.nc` from `scratch/2026-12-15/onestage/mask_to2015.py`, Lemon's `*_cal.nc`); temperature over the rest of each calibration window (Gulkana: Feb-Aug 2006 only; Lemon WY2018-22; Slate's window ends WY2015).

## Round 16 and 16t pairs (15 Dec, final round design)
Every basin gets round 16 (discharge NSE + mass or snow, WY2006-15, domain search 32 x 15, seeds 42/43) and 16t (the same + water temperature RMSE, `--search stream`, 60 x 20, hydrology masked after WY2015). No stage 2, no flow_low.
- Wolverine/Gulkana 16 = paper 1 (glacier.tex); 16t = ws-1stage 22731511, os-wolverine_general 22751383, os-gulkana 22751384, os-gulkana_general 22751385.
- Lemon 16 = r16-lemon 22755069 (`r16_lemon.jobs`, summa_r14); 16t = os-lemon 22751386, os-lemon_general 22751387.
- Slate 16 = r16-slate 22756796 (`r16_slate.jobs`); 16t = os-slate 22751388, os-slate_general 22756833 (resubmitted; 22751389 cancelled). Added scores SNOTEL 958 by KGE (summa_r14 / summa_r16t), general SWEML by correlation (summa_corr / summa_r16tc).
- `~/models/summa_r16tc` = summa_r16t + corr patch (38b78f5f), built 15 Dec. Anvil's workflow copy: /anvil/scratch/x-avanb/summa_glacier_workflow; jobs files go in its anvil/ folder.

## 15 Dec evening: 16 on the setups without the stream
- Round 16 runs on each basin's setup without stream HRUs, lake or delta; 16t on the stream case. Lemon's r16 cases (`lemon_grus_snow`, `lemon_general_grus`) already were; Slate's now use the new `slate_added` / `slate_general` (cases.yaml; no bedrock, discharge summed over the 3 GRUs, SNOTEL still HRU 7). `r16_slate.jobs` edited before 22756796 started, so that job runs them.
- calibrate.py's discharge default is now NSE (was KGE), so cases without `discharge_metric` score NSE without `DISCHARGE_METRIC`.
- `eval.slurm JOBS RANKS`: evaluations only, finished front members kept. lemon-t16-eval 22765574 (`tests_lemon.jobs 32`, wholenode) finishes lemon-t16's evaluations, which timed out at 26/51, 28/84, 34/63 and 40/80.

## 17 Dec: Slate 16 and 16t on valley floor / upland / alpine HRUs
Cases slate_added_valley, slate_general_valley, slate_added_stream_valley, slate_general_stream_valley (domains/slate_creek_valley.yaml;
make_hrus.py hru_valley), the same lines as r16_slate.jobs / onestage_slate*.jobs. DISCHARGE_METRIC=nse.
r16-slate-valley 22809979 (`r16_slate_valley.jobs 32`, 128 tasks), os-slate-valley 22809980 and os-slate_general-valley 22809981 (61 ranks, 122 tasks).
