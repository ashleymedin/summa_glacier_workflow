# Slate Creek: organic mat and ice-rich ground (2–3 Dec 2026)

Follows `scratch/2026-12-02/slate_melt/HANDOFF.md`. Everything below runs on the conserving build (multi-calib 18b12fb5:
aquiferTemp, bedStore), with the cases rebuilt and spun up again from their new cold states.

## Answers to the two questions

**The water temperature's early rise in mid-May to early June.** The warm early water comes from the inflow, not from
the discharge. In the mineral-soil setup the ground is ice-poor, so the top metre thaws within days of melt-out and the
water reaching the reach is already warm. With an organic mat over ice-rich ground, the rise comes about a week later,
closer to the gauge's slow rise (figure, panel f). The +4 K through mid-summer is the unshaded reach, the same as
before (stream-shade branch). So the early rise and the missing summer peaks have one cause: ground that thaws too
fast and too deep.

**The missing 2010 summer peaks.** The cold state started every upland soil layer at −1 m matric head, which is total
water 0.2 against a porosity of 0.43 (0.9 in a mat). SUMMA takes the starting soil water from the head, not from
`mLayerVolFracLiq`. With little ground ice there is little latent heat to stop the thaw: the soil thawed 1.5–2.5 m every
summer, and that deep, dry soil absorbed every storm. kfix 160 stays flat at 1.9 m3/s (the bucket) through all of July
and August 2010.

Starting the upland soil at 0.9 of porosity (frozen in the October state), with the 0.25 m mat, brings the storms back.
With trial 151's parameters held fixed (fitted to the dry start), HRU 5 thaws only 0.25 m, and in 2010:

| week | gauge | mat + ice-rich | mat, dry start | mineral, dry start |
|---|---|---|---|---|
| 3 Jul | 7.65 (19.7 daily peak) | 8.25 (13.9) | 3.68 | 1.89 |
| 17 Jul | 6.24 | 4.12 | 1.10 | 1.95 |
| 7 Aug | 5.72 | 3.15 | 0.73 | 1.87 |

Mineral soil alone stays flat even when ice-rich. It takes both the mat and the ice.

**2010 is also partly the forcing.** Mid-June to September, the gauge returned 170 mm of runoff from 216 mm of ERA5 rain
(SNOTEL 165 mm). That is a runoff ratio of 0.79, against 0.27–0.5 in 2007–2009, while both rain records call it an
average summer. No run reaches it: every one gives 1.6–1.9 m3/s for Jul–Sep 2010 against the gauge's 3.8, and matches or
exceeds the gauge in the other summers. So the timing of the 2010 peaks is now in the model, but their size probably is
not in the forcing.

## Results (all years calibrated, WY2006–Dec 2011)

| run | Q KGE | May–Jun | Jul–Sep | SWE KGE | T RMSE (K) | deepest thaw HRU 5 (m) |
|---|---|---|---|---|---|---|
| kfix 160, mineral, dry start (old 0.788) | 0.772 | 0.608 | −0.023 | 0.912 | 2.58 | 2.5 |
| org 151, mat, dry start (old search) | 0.724 | 0.620 | 0.379 | 0.712 | 2.91 | 1.0–1.5 |
| org 151, mat, ice-rich (pinned) | 0.526 | 0.297 | 0.419 | 0.714 | 3.29 | 0.25 |
| **org_ir 113, mat, ice-rich (searched)** | **0.790** | **0.696** | **0.487** | 0.601 | 2.90 | 1.0–1.5 |
| org_ir 149 (balanced) | 0.717 | 0.592 | 0.336 | 0.731 | 2.89 | 1.0–1.5 |
| org_ir 150 (best SWE) | 0.560 | 0.342 | 0.339 | 0.903 | 2.74 | 1.0–1.5 |
| kfix_ir 149, mineral, ice-rich | 0.714 | 0.610 | 0.272 | 0.722 | 2.67 | 1.5 |
| kfix_ir 145 (balanced) | 0.631 | 0.389 | 0.412 | 0.886 | 2.43 | 1.5 |

Figure: `slate_icerich.png` (kfix 160, org_ir 113, org_ir 149, kfix_ir 145).

- **org_ir 113 is the best discharge so far** (0.790; Jul–Sep 0.49 against kfix's −0.02), but it gets there with low
  snowfall (frozenPrecipMultip 1.2, SWE KGE 0.60). The front trades SWE for discharge more sharply than kfix's did.
- **The searched trials thaw deeper (1–1.5 m) than the pinned 151 (0.25 m).** The search lets the ground warm to fit the
  spring peak. The 2010 storms then come back only partly: org_ir 113 gives 4.4 m3/s in the week of 3 July, against
  8.3 for the pinned 151 and 7.65 at the gauge.
- **org_ir 149 and 150 shut the bucket off** (aquiferBaseflowRate at its 1e-8 floor) and drain through macropores at
  6.7e-3 m/s. 113 keeps the bucket (0.1). The front holds two different structures.
- **Without the mat (kfix_ir), late summer is worse** (Jul–Sep 0.27 at the best Q) but SWE is better.

| parameter | org_ir 113 | org_ir 149 | kfix_ir 145 | kfix 160 |
|---|---|---|---|---|
| aquiferBaseflowRate | 0.0997 | 1e-8 | 0.00357 | 0.00718 |
| aquiferBaseflowExp | 2.91 | 2.76 | 5.16 | 6.97 |
| k_macropore@upland | 2.1e-5 | 6.7e-3 | 6.2e-6 | 3e-7 |
| kAnisotropic | 15.1 | 12.7 | 283 | 217 |
| fieldCapacity@upland | 0.106 | 0.135 | 0.091 | 0.087 |
| frozenPrecipMultip@upland | 1.20 | 1.31 | 1.58 | 1.59 |
| fixedThermalCond_snow | 0.275 | 0.107 | 0.23 | 0.105 |
| albedoMinSpring | 0.518 | 0.649 | 0.646 | 0.516 |
| f_impede | 1.56 | 1.67 | 6.59 | — |

## Decisions for you

1. **Keep the ice-rich start?** I think yes: permafrost below the active layer is ice-rich, and it is an initial
   condition, not a flux, so it doesn't break the conservation rule. 0.9 of porosity is my choice; nothing calibrates it.
   It goes in as `ice_rich: 0.9` in cases.yaml (soil_ice_rich.py). The one-year spin-up doesn't build ground ice on its
   own, and a dry start stays dry. Other cold-region cases may want it too (Lemon, Wolverine and Gulkana uplands).
2. **Keep the mat?** With ice-rich ground it helps late summer (Jul–Sep 0.49 vs 0.27). The mat needs SUMMA branch
   layer-params (952b339b) to read the per-layer parameters, and layer-transmissivity (27051fd0) so the mat drains
   at its own conductivity.
3. **The SWE trade-off.** The best discharge needs low snowfall. Either accept a balanced trial (149) or look at why
   (spring melt too fast at the forest HRU, or the fixed snow conductivity fighting the thaw).
4. **2010.** Accept that ERA5 misses the 2010 summer rain, or look for a second rain source (the gauge's own
   precipitation, or a higher-elevation station).

## SUMMA branches (not merged, rebased on 18b12fb5)

- `layer-params` (worktree summa_slate): 952b339b reads a (dom, depth, hru) trial parameter's depth from its 2nd
  dimension, as the read does. Changelog entry 101 (f193eac0).
- `layer-transmissivity` (worktree summa_layerk, on top of layer-params): 27051fd0 makes each layer of a
  constant-profile column drain sideways at its own macropore conductivity; uniform columns are unchanged
  (bit-identical on kfix 160). Changelog entry −102 (b6cee077).
- Both builds are in `build/cmake_build_mizu`. The numbers 101 and −102 follow multi-calib's 100.

## Workflow changes (committed)

- `organic_layer.py`: the mat's per-layer peat values; reads cold states with or without `nBedrock` and `scalarv`
  (SUMMA now adds the bedrock layers itself, so the cold state holds the 8 hydrologic layers).
- `soil_ice_rich.py` (new): sets the upland cold-state matric head so total water is a fraction of each layer's porosity.
- `build_cases.py`: `organic`, `organic_set`, `ice_rich` keys; a rebuild lays the mat on the kept `trialParams_noOrganic.nc`.
- `cases.yaml`: `slate_stream_org_ir` and `slate_stream_kfix_ir`. `slate_stream_org3` (peat at k 1e-3) scored worse
  and its run folder is deleted.
- Scripts here: `org_scores.py` (scores and deepest thaw), `profile.py` (layer T, liquid, ice), `flowparts.py`,
  `rerun_best.sh`, `rerun_org.sh` (CASE= SEARCH= to rerun on another input folder), `search_org_ir.sh`,
  `search_kfix_ir.sh`, `summer_rain.py`, `wt_cycle.py`.

## Runs kept

- `runs/slate_stream_org_ir/mc_org_ir` and `_rerun/sample_{113,149,150}`
- `runs/slate_stream_kfix_ir/mc_kfix_ir` and `_rerun/sample_{145,149}`
- `runs/slate_stream_kfix/mc_kfix_rerun/sample_160` (new build) and `sample_160_icerich`
- `runs/slate_stream_org/mc_org_v1` (the old search, old physics) and `mc_org_v1_rerun/sample_151_icerich`

## Next steps

- Search org_ir with SWE weighted up, or with frozenPrecipMultip@upland bounded at the kfix value, to see whether the
  discharge gain survives with the snowpack right.
- Try a shallower thaw: the pinned 151 (0.25 m) made the storms but lost the baseflow; the searched trials (1–1.5 m)
  kept the baseflow and lost half the storms. f_impede and the mat's dry conductivity are the levers.
- Simplify back: is the mat's own conductivity needed once the ground is ice-rich (search org_ir on multi-calib alone,
  without layer-transmissivity)?
- Water temperature: rerun the best trial on the stream-shade branch to see the summer bias without the unshaded reach.
