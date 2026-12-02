# Lemon and Slate: SUMMA options that did not conserve energy or water are gone (multi-calib, 2 Dec 2026)

The user's rule: no SUMMA option may add heat or water from outside the model's budgets, however well it scores.
Rebuild your cases on multi-calib 18b12fb5 or later and spin them up again before any new run.

## What changed in SUMMA
| Change | What it means for your cases |
|---|---|
| `gwTemp airTemp` removed (4770b0ec) | `C_ATGW` and `gwTempWindow` in a parameter file are skipped with a warning. `slate_stream_airgw` cannot run on the new build. |
| `hyporhTdyn proxy` removed, replaced by `bedStore` (0f3a5259) | `bedStore` passes `hypFrac` of the reach inflow through the bed's top layer and back. `hypLag` is skipped with a warning. On Wolverine and Gulkana it changes the daily scores by 0.002 K or less and costs nothing. |
| `gwTemp soilBase` rejected with `bigBuckt`/`bbLatflow` (57d339ba) | The bucket's baseflow left at the soil base's temperature without the heat its recharge carried in. `aquiferTemp` is the default with a bucket. A spin-up written under soilBase has a stale `scalarAquiferTemp`, so spin up again. |
| `gwMixDepth` removed | The bucket mixes as a whole. |
| Surface runoff at its own water temperature (00dbd743) | It is the rain, drip and melt that ran off, no longer the top soil layer's temperature. |
| Drainage not floored at 0 °C (3fa3a96f) | Water leaving a soil layer carries that layer's temperature, the heat the layer lost. |
| Frozen wetland's minimum liquid (3fa3a96f) | The 1 cm now comes from the outflow, not from melting the cover without latent heat. |
| MODFLOW seepage takes GWE's temperature when `gwTemp = aquiferTemp` (9a03ff6f) | The check used to read `deepTherml`, so it never took effect. |

## Already done in the workflow (380a8d5)
- cases.yaml: every `hyporhTdyn: proxy` is now `bedStore`, and every `gwTemp: soilBase` is now `aquiferTemp`, Lemon and Slate included.
- tests/: hypLag is removed, and the decision files use `bedStore` with a bucket aquifer.

## Still coming (branch area-conserve, not merged)
- Area changes (reach growth, wetland opening, glacier domains) will move snow, soil, canopy and bucket water with the area.
- Ground the ice leaves will start saturated at 0 °C, with the water taken from runoff as a debt. Ground the ice covers gives its water to runoff.
- Its first test found the stream domain's first-step runoff of about −11 m/s (40 km of water), which the old negative-runoff clamp hid. That has to be fixed first.
- A recalibration is likely once this lands.

## Results with the conserving options (Wolverine and Gulkana, aquiferTemp + bedStore)
- RMSE: Wolverine 0.60 / 0.65 K, Gulkana 0.91 / 0.68 K, against 0.58 / 0.56 / 0.45 / 0.60 with soilBase and proxy.
- The bucket keeps 1.5–3 °C through winter, because nothing cools it after autumn recharge from a 3–4 °C soil base. That warms the spring reach (Wolverine April 1.6 °C against the gauge's 0.2).
- The fix under discussion: the bucket's heat lives in the top bedrock layer, so the rock's conduction cools it, with no new water states.
- Scripts are in scratch/2026-12-02/stream_aq/.
