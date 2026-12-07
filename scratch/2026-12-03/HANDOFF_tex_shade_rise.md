# Handoff: update glacier_forcing_runs.tex for shade and the corrected rise (3 Dec 2026)

`/Users/amedin/Research/USask/Writeups/summa_sundials_svn/coldstream/streamtemp/glacier_forcing_runs.tex`. Not a git repo of ours to
commit into beyond the user's normal flow — edit only.

## Stale

- "Shade from the maps" (~L1332–1354): says the stream-shade branch is not merged. It is merged into multi-calib (519358ba),
  layer-params (5201292c) and layer-transmissivity (5f7e1154); changelog 101 / 102 / 103.
- No rerun results. Add (trial 113, `scratch/2026-12-03/stream_shade/shade_scores.py`):
  - Slate Q KGE / water RMSE: c01 0.790 / 2.90 → shd 0.789 / 2.41; pf 0.776 / 2.88 → pfshd 0.776 / 2.39.
  - Glacier water RMSE: 420 0.60 → 0.58, 440 0.64 → 0.63, 454 0.58 → 0.57, 465 0.67 → 0.63; Q and MB unchanged.
  - Glacier shade values: Wolverine 0.209, Gulkana 0.242 (fan-trimmed), Lemon 0.39 / 0.47 / 0.59.
- Bank trees: no overhang (Meta canopy p50 0 m in the 10 m strip, >5 m on 1–6%; `stream_shade/bank_trees.py`).
- "Why the water warms too early" (~L1317–1330): the inflow numbers (5.5 / 9.5 / 10.8) came from `rise.py` reading the wrong HRUs
  (fixed 130bd7a). Corrected (pfshd): inflow 5.2 / 8.3 / 9.8 against gauge 4.7 / 7.8 / 9.6 and outlet 6.5 / 11.9 / 13.1; on c01
  5.4 / 8.7 / 9.9. The conclusion changes: the inflow is only ~0.5 K warm; the reaches add ~3 K each, June flow is 35% low, surface
  runoff enters at rain temperature, friction ~1.3 K on Myrtle. Point to the open items (the sibling handoffs).

Wait until at least `HANDOFF_slate_june_water.md` or `HANDOFF_slate_runoff_mat.md` has a result if you want the paragraph to state
the fix, not just the diagnosis.

## Done (3 Dec, late)

Text updated with the diagnosis (rise paragraph, shade paragraph, the "not merged" bullet ~L1121). No figure yet: once `sample_113_pfjw`
and `sample_113_pfmat0` finish, make one Slate figure (`plot_slate_runs.py`, panels as `slate_wetdays`) with 113 c01/shd/pf/pfshd and the
fix, then state the fix in the rise paragraph ("Each is being followed up") and point the shade paragraph at the figure.

## 4 Dec

Rise paragraph rewritten as a list: friction counted twice, reach volume growth, frozen ground from the 2 m root zone (all fixed),
and the short flow left. It no longer waits on `pfjw`/`pfmat0`: the combined result and the Slate figure wait on Slate's round-12
trial (`scratch/2026-12-04/r12/HANDOFF_r12.md`).

## 8 Dec

Done. Rounds 12 and 13 and `fig:slate_best` were already in; the rise paragraph now states the combined round-13 result (trial 131:
May within 0.2 K, June +1.2, July +1.6, water 1.61 / 1.18 K) and the shade paragraph points at the figure.
