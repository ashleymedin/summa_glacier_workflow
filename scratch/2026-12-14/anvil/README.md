# Glacier calibrations on Anvil (from 14 Dec 2026)

- Code/inputs: `sync.sh` copies the workflow code, case inputs, observations and SUMMA forcing to `/anvil/scratch/x-avanb/summa_glacier_workflow` (forcing_path.txt rewritten). Rerun it after local input changes; copy a calibration's `output/*.nc` and `config.toml` before rerunning trials of it there.
- SUMMA: `~/models/summa_r14` = ca7ceb78 (round 15/16 binary); `~/models/summa_corr` = ca7ceb78 + corr metric (branch corr-metric, 38b78f5f, local worktree summa_corr). Built with the Sagehen modules (`env.anvil.bash`).
- Python: conda env `/anvil/scratch/x-avanb/envs/glacier`.
- Check: trial 392 of wolverine_general calibration_r15_noflow reruns to NSE 0.8507788, wgms_amce 391.515968 (laptop the same).
- `batch.slurm JOBS RANKS`: every search in a jobs file at once, then evaluations. Account ees250064. `sbatch -J NAME --partition=wholenode --ntasks=128 batch.slurm tests_slate.jobs 16`.
- 14 Dec: slate-t16 (22726823, 8 searches) and lemon-t16 (22726824, 4 searches), 16 x 10, seed 42, no flow_low. Logs in `anvil/logs` on Anvil.
