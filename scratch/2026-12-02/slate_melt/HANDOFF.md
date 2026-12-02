# Slate handoff, 2 Dec afternoon: why the melt is late, and a better run

Picked up from `../../2026-12-01/slate_store/HANDOFF.md` (late-summer store fixed; mc_added_fc 121: Q KGE 0.77, SWE KGE 0.88). Record: `../../2026-11-26/slate/NOTES.md`, last section. Plan doc (Stream Wetland Temperature Plan, Third basin): subsection "Slate discharge and snow (1–2 Dec)".

## Result
New search `mc_kfix` (case `slate_stream_kfix`: fixed snow thermal conductivity, searched with the spring albedo floor) beats mc_added_fc on discharge and both snow targets. Six years, all calibrated (water temperature not fitted):

| Trial | Q KGE | May–Jun Q KGE | SNOTEL SWE KGE | MODIS SCA RMSE | Melt-out after MODIS | Water T RMSE |
|---|---|---|---|---|---|---|
| mc_added_fc 121 (before) | 0.766 | 0.622 | 0.880 | 0.166 | 14.7 d | 2.13 K |
| mc_kfix 160 (best Q) | 0.788 | 0.653 | 0.913 | 0.139 | 11.2 d | 2.58 K |
| mc_kfix 150 (balanced) | 0.780 | 0.671 | 0.914 | 0.135 | 10.8 d | 2.64 K |

- The whole front takes snow conductivity 0.104 (bottom of [0.1, 0.35]; taiga depth hoar 0.05–0.15, Jordan gives 0.16–0.2) and albedoMinSpring 0.52 (default 0.65).
- Figure: `slate_kfix.pdf` (121, 160, 150). The early-May rise is caught; June recession falls too fast (2.9 vs 4.0 m³/s) and Sep–Oct runs a bit high.
- Water T is 0.45–0.5 K worse: earlier melt opens the reach about two weeks before the gauge warms.

## Found
- Late melt is not snow amount, air, albedo floor, forest LAI or spring snowfall: each moves melt-out 0–3 d on 121, all together 2–5. From 1 Apr to melt-out, 10–39 MJ/m² of the snow's surface gain goes into soil at −11 to −14 °C (SNOTEL soil about 0 °C).
- The MODIS lag overstates the delay: in 2007 MODIS clears the basin by 4 May but the gauge stays near zero to 10 May and peaks 24 May, like the model; the gauge's spring peaks fall on the model's in five of six years.
- Rain peaks: no surface runoff and no lateral response to rain; qSurfScale is inert (root zone never near full). Rain soaks into the deep-thawed mineral column.
- Thaw is 2.5 m every year (Coldfoot 63 cm). Soil conductivity by constituents (mixConstit, thCond_soil 1.5) brings it to 1.5–2.5 m only.

## Decisions for you
1. **Adopt snow conductivity for Slate?** smnv2000 at about 0.1 (or a fixed taiga value, unsearched). It is a decision change (thCondSnow) on this case only; the glacier cases still use jrdn1991. If general, it needs testing on Wolverine/Gulkana (tundra snow is wind slab, conductivity 0.2–0.4, so probably not one value everywhere).
2. **albedoMinSpring** is unsearched everywhere at 0.65; the Slate front wants 0.52. Worth adding to the general search?
3. **Organic layer.** The cold ground (late melt), the deep thaw (late store, now patched by field capacity 0.087) and the missing rain peaks all point to it. You said not yet; it is now the main structural lever left for Slate.

## Ran / files
- Sensitivity reruns of 121 (scripts `rerun_*.sh`, inputs remade by `make_inputs.sh`; outputs deleted except `sample_121_energy`). Scores `scores.py`; melt-out `hru_meltout.py`; energy `energy.py`, `hru7.py`, `budget_melt.py`; thaw `thaw.py`.
- Search `search.sh` → `runs/slate_stream_kfix/mc_kfix`; reruns `rerun_kfix.sh` → `mc_kfix_rerun/sample_160`, `sample_150`.
- `cases.yaml`: new case `slate_stream_kfix` (inputs copied from slate_stream_short's 1 Dec build, so no wetted width; forcing symlinked).
- `plot_slate_runs.py`: a label's first word names its setup, so labels can carry the trial.

## Next
1. Your decisions above.
2. June recession on 160/150 (2.9 vs 4.0 m³/s): probably the faster albedo decay melting the uplands early; check per-HRU melt and June lateral flow.
3. Water temperature when it comes off hold: the earlier-opening reach (shade branch stream-shade, interception).
