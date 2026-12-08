# Wolverine stream-temperature search: handoff (30 Nov)

## Done, superseded
Everything in this folder (25 Nov) ran on the round 9 trials and the old advective fluxes (summa_next, bf5ddb11). It was a setup test.
`scratch/2026-11-30/stream_final` (commit 9c88419) replaces it: stream cases rebuilt on the round 10b parents, Figs 2, 3 and 7
redrawn from wolverine_added_10b s43 trial 420 and gulkana_added_10b trial 440, on summa_perched. Its run.sh was rerunning at
14:55 on 30 Nov.

## Still to do: the full search itself
Nothing has run it yet. On wolverine_stream_delta, once stream_final/run.sh has finished (it rebuilds and spins up the case):

    cd runs; SUMMA_DIR=<the binary stream_final used> caffeinate -ims python calibrate.py calibrate wolverine_stream_delta \
      --search stream --pin-trial calibration_final:420 --population <n> --generations <>=2> --ranks <2-3> --name <name>

- `calibration_final` already links to ../wolverine_added_10b/calibration_s43.
- Confirm the pin (420) and the search size with the user first.
- `--search stream` changed after 25 Nov (runs/calibrate.py): wetlandStorageK is held at 600 s, and the wind factor and
  air cooling are gone (2c83ab66, no lake wind or air cooling). It now searches wetlandMinDepth and wetlandPoolCooling
  (0-8 K), plus DOMAIN, and holds the lake-ice albedos.
- After the search: check the routed baseline KGE against the pin. On round 9 it fell from 0.90 to 0.87 once the
  wetland was routed. Compare with stream_b (0.39 K best temperature, KGE 0.80 there; 0.91 best KGE). They aren't like for like:
  stream_b searched glacier parameters over WY2006-19.

## What the setup test showed (old fluxes, round 9 pin 465, 12 x 8)
- Water-temperature RMSE: no failed trials. The best trial (79) scored 0.686 K at KGE 0.874.
  Uncalibrated it was 1.29 K, and 0.86 K with no lake. Calibrating barely changed KGE (0.864-0.874).
- wetlandStorageK went to its 600 s floor (now held there) and the wind factor to its upper limit, 1. Pooling was about 3.1 K.
- May was too warm (+2.6 K with lake and delta, +1.0 K with no lake). Pooling acts only on the wetland, so it can't
  remove the no-lake part.

## Open items
- Gulkana fan opens late (Aug in 2006, against 11 Jun in round 5b). On round 9 it barely helped: 0.70 K against 0.71 K
  with no fan. The flow scaling and the four added parameter lines made no difference. Untested suspects: the lake-ice
  and wetland-precipitation code (0c154554, cdcd1d9b, 3bc8b2d1) or the trial. Check whether stream_final's fan still
  opens late.
- Wetland profile by domain: prof/ (29 samples) gives shares by routine only. Column solver 73%, stream network 8%,
  forcing read 9%. A split by domain needs a different tool.
- glacier_forcing_runs.tex: the body text and Table 7 (tab:wetland) still quote old trials (Table 7: trial 405).
