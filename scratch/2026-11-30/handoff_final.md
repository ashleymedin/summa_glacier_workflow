# Handoff, 30 Nov 2026: final runs, cleanup, coldstream Figs 2–7

## Final runs (glacier.tex and coldstream)
- General (round 10): wolverine_general s43 #454, gulkana_general s43 #465.
- Added-data (round 10b, no rain or upland snowfall rise): wolverine_added_10b s43 #420, gulkana_added_10b s42 #440.
- 10b forcing now lives in data/domain_{Wolverine,Gulkana}/forcing/SUMMA_input/station_corrected; the _10b domains and backups are gone.

## Stream cases
- wolverine_stream_delta, gulkana_stream and the variants (wolverine_stream_lake, gulkana_stream_fan, gulkana_stream_nowet) are rebuilt
  on the *_added_10b parents and spun up on summa_perched 1b9d7f5b (bedrockLyrs, groundwater from the deepest wet soil layer e856ed0a,
  no lake wind/air cooling 2c83ab66, advective-heat fix fd892832 included).
- Reruns: runs/{wolverine_stream_delta,gulkana_stream}/calibration_final_rerun, from stream_final/run.sh; figures from stream_final/figs.sh.
- sample_440_fan_oldrule is the fan on summa_r10 9f34c049 (groundwater at the bedrock base).

## Gulkana deep thermal options (fan, gauge record 24 Feb–12 Aug 2006)
| option | winter (to 20 May) bias / RMSE K | Jul–Aug RMSE | all RMSE |
|---|---|---|---|
| bedrockLyrs, deepest wet layer (current) | +0.60 / 0.61 | 0.56 | 0.64 |
| none | +0.48 / 0.50 | 0.60 | 0.60 |
| aquiferTemp | +1.82 / 1.82 | 0.56 | 1.39 |
| airTempGW | +0.17 / 0.17 | 0.30 | 0.43 |
| bedrockLyrs, bedrock base (old rule) | +0.16 / 0.17 | 0.61 | 0.51 |

The winter record discriminates: the current rule puts 0.6 K of groundwater heat into an ice-covered stream the gauge reads at ~0 °C.
The old rule and airTempGW both fit winter; only airTempGW also fits Jul–Aug. One gauge-year at one site, and the gauge reads
slightly below 0 °C in winter (sensor offset?), so treat it as a pointer, not a decision. Wolverine has no winter record to check against.
Not run at Wolverine yet: a Wolverine airTempGW / old-rule rerun would show whether its summer fit holds.

## Wolverine temperature, trial 420 (RMSE K, WY2016–22 / WY2023–26)
no lake 0.84/1.11, delta 0.59/0.66, settling lake with fetch 0.59/0.76, lake held full 0.55/0.57 (but its area runs 0.057 km2
against imagery's 0.03); the settling lake warms JJAS gauge flow 0.35 K.

## Coldstream text still stale (glacier_forcing_runs.tex, captions done)
- Prose around Figs 2–3 (~lines 130–150, 186–195): numbers and "round 3" wording are from earlier runs; the Gulkana fan no longer
  "stays frozen until 8 August" (that claim was removed from the caption).
- Table tab:wetland is still trial 405; tab_lake_heat.tex (stream_final) has the 420 numbers to replace it.
- Lines ~543–580 (trial 405 tests) and ~709–749 (stream_cheap_r9 search on round 9's 465): real experiments on those trials;
  rerun on 420 if the paper needs them on the final calibration.

## Panel layout
plot_setup_runs.py panels are shorter (1.6 in per row), "held out" moved to the right edge, no repeated "Water year" label,
extra temperature specs beyond three go in panel (f) only. glacier.tex's wolverine_best/gulkana_best pick this up on their next redraw
(scratch/2026-11-26/paper1r10/redraw.sh); not redrawn yet.

## Gulkana KGE
Not inflated by winter: May–Nov KGE differs from all-months by 0.01–0.03. Optionally quote May–Nov in the paper.

## Disk
- Still to run (the safety check blocked it): `ls -d scratch/2026-1[01]-* | grep -vE '2026-11-2[56]' | xargs git clean -X -d -f` (scratch 5.1G).
- Remaining candidates: runs/stream_a (~120M), data/external (13G).
