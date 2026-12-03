# Handoff: Lemon Creek after the reach-friction fix (3 Dec 2026)

For the coldstream paper. Commit locally, never push, no Co-Authored-By. Don't change the build under a running calibration: do this
once the current Lemon calibration finishes, or fold it into the next one.

## What changed in SUMMA

multi-calib `8c425faa` (merge of `reach-friction` 72e77110), `streamTemp.f90`. Friction heat was ρ g Q_out · drop / A_wet, which
charged every drop of water the reach's whole fall. It is now ρ g (Q_up + Q_lat/2) · drop / A_wet: water from upstream reaches falls
the whole drop, and lateral inflow, entering along the reach, falls half of it on average. Below a glacier front with
`reachOutletElev` set, all the water falls from the front (Q_up + Q_lat), so Wolverine and Gulkana moved by < 0.01 K. On Slate 113,
June cooled 0.56 K. Details and scripts: `HANDOFF_reach_friction.md`, `reach_friction/`.

## Why Lemon moves

`lemon_stream_grus` doesn't set `reachOutletElev`, so its gauge reach (seg 3, 11.3 km, slope 0.104) takes slope × length × open
fraction, the 418 m in `glacier_forcing_runs.tex`. Segs 1 and 2 drain into it as upstream inflow and still get the full fall. Seg 3's
own lateral inflow (the Lemon Creek Glacier runoff of its GRU) now gets half: about 0.49 K where it was 0.98 K.

## To do

1. Check that `summa_lemon` (`precip-multiplier`) has 8c425faa: merge multi-calib in, or rebase as `HANDOFF_lemon_restart.md` says, and
   rebuild `build/cmake_build_mizu`.
2. Rerun the current best Lemon trial from the old build and the new one, and compare monthly water temperature at the gauge
   (`reach_friction/fric_compare.py <case>:<rerun>:<old>:<new>`; add `--extra scalarStreamFrictionHeat` to the rerun).
3. Decide whether Lemon's lateral water really enters along the reach. If the glacier runoff enters at the glacier front at the top of
   seg 3, set `reachOutletElev` to the gauge elevation so the reach falls from the modelled front and the water gets the full fall, as
   at Wolverine and Gulkana.
4. Rewrite `glacier_forcing_runs.tex` ~L991–992 ("Friction turns the gauge reach's 418 m fall into 0.98 K at every flow; ... Thomas
   and Ptarmigan water, which joins near the reach's head, is charged little more fall than it makes") with the new May numbers. Note
   that the "at every flow" claim no longer holds: the warming now depends on the share of upstream and lateral water.
