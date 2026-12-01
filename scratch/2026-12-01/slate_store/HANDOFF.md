# Slate handoff, 1 Dec night: the late-summer store

User's decisions tonight: work on the late-summer store first; code changes on a branch allowed; no organic layer yet. Later: Coldfoot's 63 cm active layer may set up the soil if needed (added data; how to make it general is open). If results improve, redraw the time series figure.

## Found
- Thawed ground ice (~260 mm a summer) becomes soil liquid held at or under field capacity in the 1-2.5 m layers, and bbLatflow moves only water above field capacity, so it never reaches the stream and refreezes in autumn. Details in `../../2026-11-26/slate/NOTES.md`, last section.
- Lowering upland field capacity to 0.10 on trial 136 drains it: Aug-Sep flow 2-3x, but a month late (October 3.0 m3/s vs gauge 1.2) and May down. Parameters fitted to the old field capacity, so a search.

## Result (search done)
- mc_added_fc: field capacity 0.095 fixes Aug-Oct (within 0.1 m3/s of the gauge each month); six-year Q KGE 0.77 (121) / 0.71 (154 balanced), SWE KGE 0.88, water T 2.0-2.1 K unfitted. Figure `slate_fc.pdf`. NOTES.md has the table.
- Left: rain peaks too damped, melt-out 15 d late, early-May rise missed. The 63 cm soil setup is not needed for the store; it may still matter for melt timing/water T (soil heat).

## Ran
- `search.sh`: search `mc_added_fc`, six years, discharge + SNOTEL SWE, fieldCapacity@upland [0.08, 0.2] added (cases.yaml slate_stream_short). 16x10 on 4 ranks, sharing the machine with another session's Lemon search. Log `search.log`, run `runs/slate_stream_short/mc_added_fc`.

## Next
1. When it finishes: pick.py, then rerun the best-Q and balanced trials as `../slate_full/rerun.sh` does (name mc_added_fc), `../slate_full/timing.py mc_added_full_rerun:136 mc_added_fc_rerun:<n>`, and `budget.py` on a budget rerun.
2. If the store still drains too late, the cause is the deep thaw (2.5-4 m vs Coldfoot's 63 cm active layer): the water sits too deep and drains as the thaw peaks in Sep-Oct. Options: an organic surface layer (user said not yet), or a SUMMA change on a branch.
3. Figure: `slate_full_before.pdf` is mc_added_full 136/147 (`plot_slate_runs.py --no-held`, new flag for all-calibrated searches). If mc_added_fc is better, redraw with its trials beside 136 (user asked).
4. Then melt timing (12-14 d late): spring air bias, forest HRU 7.
