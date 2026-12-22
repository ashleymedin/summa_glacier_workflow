# River-ice breakup (Salcha, Matanuska), 23 Dec 07:15 JST

Laptop goes offline and on battery about now. Nothing of this work runs on it.
Plan doc: https://claude.ai/artifact/HSQWz6L7VgumsapEBSLpJJ. Earlier notes: `../2026-12-21/HANDOFF_breakup.md`, `../2026-12-22/HANDOFF_matanuska.md`.

## Running
- **Salcha discharge search: Anvil job 22906662** (`r16-salcha-valley`, `wide`, 1 node, 128 tasks, 10 h limit). Pending on priority at 17:09 EST 22 Dec, no start estimate.
  Round-16 settings: discharge NSE + SWEML SWE, 32 x 15, seeds 42 and 43, WY2006-15, then the evaluation. Expect 2-4 h of search once it starts.
  - Build `~/models/summa_breakup` = branch `dynamic-breakup` f3c4fac0. Job file `../2026-12-22/r16_salcha_valley.jobs`, copied up by `sync_salcha.sh`.
  - Output: `/anvil/scratch/x-avanb/summa_glacier_workflow/runs/salcha_general_valley/{r16,r16_s43}`; logs in `anvil/logs` there.
- The Slate valley searches (22888196, 22888197, 22888201) are estimated for 24 Dec about 14:00 EST. All other queued jobs belong to other work.

## Done
- ERA5 complete through Aug 2026 for both basins. NCAR lacks September's precipitation and radiation; the cases end July 2026, so it is not needed.
- Salcha cases `salcha_general_valley` and `salcha_general_stream_valley` built. Class "silt loam" added to `domain_soil_params.py`.
- Breakup test on default parameters (`../2026-12-22/breakup_test.py`, read with `breakup_read.py`). Day the ice leaves the gauge reach:

| year | observed | off | ratio 0 | 0.5 | 1 | 1.5 |
|---|---|---|---|---|---|---|
| 2005 | 29 Apr | 10 May | 24 Apr | 28 Apr | 25 Apr | 28 Apr |
| 2006 | 10 May | 26 Apr | 12 May | 6 May | 26 Apr | 26 Apr |

  Do not pick a ratio from this: winter flow is 0.1-1 m3/s against 6-8 observed, and in 2006 ratios 1 and 1.5 had no ice run.

## Added later, 23 Dec
- multi-calib 2c29b164 (its 21 Dec kirchhoff commits and the surrogate screening reverts) is merged into `dynamic-breakup`, 9c1cde1b, pushed. It compiles; no run made with it.
  The laptop's `summa_breakup/bin` and Anvil's `~/models/summa_breakup` are still f3c4fac0. Leave Anvil's alone until job 22906662 has finished.
- Job 22906662: Slurm now estimates a start on 25 Dec 20:51 (Anvil time).
- The CDS pressure-level jobs for Salcha and Matanuska are stopped; Lemon's and Slate's CDS jobs still run.
- The Matanuska glacier cutoff may change: table of cutoffs and how to change it are in the plan doc, Basin setup.

## Watch out
- **Do not run spinup.py on Salcha.** 30 cycles warm the ground at 3 m to 4-9 C; the permafrost map has about -3 to 0. The search starts from the mapped cold state.
  The cause is not found, and the long runs may thaw the permafrost too.
- **Matanuska's glacier-size cutoff is the user's, in another session.** It is committed (839c47e, 41 glaciers of at least 1 km2) and both cases build and run WY2005.
- Salcha's width exponent stays 0.12 (4af4958). It affects the stream case only.
- `runs/salcha_*`, `runs/matanuska_*` and their `data/domain_*` are not committed; do not clean them up.

## Next
1. `ssh anv squeue -j 22906662`. When done, copy `r16` and `r16_s43` back beside the case.
2. Check winter flow against 6-8 m3/s, and ground temperature at 3 m over the run. If either is off, fix that before breakup.
3. Put the picked parameters in `salcha_general_stream_valley` and rerun `breakup_test.py` over all years, against the 22 observed breakup dates:
   `SUMMA_DIR=../summa_breakup scratch/2026-12-22/breakup_test.py salcha_general_stream_valley START END off 0 0.5 1 1.5`
4. Compare the Slate valley searches with round 16's bands. They use older builds, so the comparison with Salcha is not exact.
5. Merging `dynamic-breakup` into multi-calib needs the user's OK.
