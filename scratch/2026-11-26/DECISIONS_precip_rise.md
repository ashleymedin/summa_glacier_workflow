> **Final (30 Nov 2026):** round 10b is the adopted added-data setup and round 10 the final general setup for glacier.tex. The 10b forcing now lives in `data/domain_{Wolverine,Gulkana}`, and the `_10b` shadow domains are gone.

# Precipitation rise above the gauges: decisions, 26 Nov 2026 (Ashley)

Two uses of the stakes' gradient (precipElevGrad) above the highest gauge were questioned:
- **Item 1, rain:** `rain_grad` in the domain yaml, multiplied into the station-corrected forcing (since 18 Nov, so in round 9).
- **Item 4, upland snow:** `upland_snow_grad` in cases.yaml (new in round 10).

The gradient is fitted to winter balances on the glaciers. SNOTEL and snow courses have no off-glacier site above the gauges to test it: at Wolverine (gauge 990 m)
seven sites at 567-1052 m give about 0.0003 per m (1 May, 2019-26, against 0.00175); at Gulkana (gauge 1725 m) one pair up to 1536 m, two years, gives 0.0023-0.0025;
at Lemon a pair at 372-539 m gives 0.0024 (phase and melt mixed in). The old courses on the glaciers do not count.

| Glacier | Item 1, rain | Item 4, upland snow |
|---|---|---|
| Wolverine, Gulkana (added-data) | dropped in round 10b | dropped in round 10b |
| Lemon | **kept**: the gauge is at sea level (6 m, Juneau Airport), all of the basin is far above it, and its precipitation is probably just really wrong | **undecided**: from the paired run on the advective-heat code |

Round 10 runs with both, round 10b with neither, on the same code, so their difference is items 1 and 4 together; round 9 had item 1, the old code, and no item 4.
10b is therefore not a physics-only comparison with round 9. General cases have neither, and round 10's stand.

Lemon so far (old code, cheap 12 x 8 searches, one seed each): flat upland multiplier 4.8-5.0 (limit 5), with the rise 1.67-1.92 (limit 2); evaluation KGE (WY2016-20) of
balanced trials 0.79 flat against 0.71-0.72, not like for like because the flat case's calibration years include WY2016-20. Lemon wants much more upland snow than the airport
gives; the rise supplies part of it without improving the fit. Item 1 is in both cases, so Lemon does not test it. Paired run: `lemon_grus` and `lemon_grus_snow`,
`cheap_adv`, scratch/2026-11-25/lemon_pair_adv.sh, queued behind round 10. No upland snow note goes in glacier_forcing_runs.tex until it is decided.

After 10b, if adopted: rebuild `wolverine_stream_delta` and `gulkana_stream` (they inherit the key), and take the rise (eq. uplandsnow, the rain sentence, the
forcing-table entry, the 0.4-4 range) out of glacier.tex.

## Lemon item 4: the paired run (26 Nov, for Ashley to decide)

`lemon_grus` (flat) and `lemon_grus_snow` (rise), `cheap_adv`, on the advective-heat code (summa_adv, fd892832), 12 x 8, seed 42, same masked windows:
discharge calibrated WY2006-15 and held out WY2016-20, stakes held out WY2023-26, Hugonnet (cumulative change from WY2006, RMSE) on the calibration years.
Balanced = post_merge's pick on the discharge-stakes front. `lemon_pair_compare.py`.

| | Flat, balanced (74) | Rise, balanced (72) | Flat, front median | Rise, front median |
|---|---|---|---|---|
| Discharge KGE, calibration | 0.784 | **0.827** | 0.717 | 0.783 |
| Discharge KGE, held out | 0.684 | **0.771** | 0.622 | 0.707 |
| Stakes RMSE, calibration (mm) | 299 | 297 | 338 | 333 |
| Stakes RMSE, held out (mm) | 275 | 270 | 362 | 355 |
| Hugonnet Thomas (G1) | 23,477 | **7,031** | 11,583 | 3,567 |
| Hugonnet Ptarmigan (G2) | 7,243 | **2,776** | 5,695 | 6,080 |
| Upland multiplier (bounds) | 3.87 (0.2-5) | 1.85 (0.4-2) | 3.30 | 1.75 |

- Like for like, the rise is better on discharge (+0.04 calibration, +0.09 held out) and on both Hugonnet glaciers, and level on the stakes.
- The flat case is off its bound on the new code (3.9-4.1 on its best-discharge members, one member of 48 at 5.0); on the old code it sat at 4.8-5.0.
- The rise's multiplier is 1.85-1.86 on its best members, 93% of its limit of 2.
- One seed of a cheap search only.

**Recommendation:** keep the rise for Lemon (calibrate `lemon_grus_snow`), with its bounds widened from 0.4-2 to 0.4-3 so the 32 x 15 search is not stopped at 2. With the rise, Lemon has both items and Wolverine and Gulkana have neither; glacier.tex keeps eq. uplandsnow for Lemon only.
Launcher: `lemon_r10.sh <case>` (32 x 15, seeds 42 then 43, 4 ranks, summa_r10, then lemon_post.py).

**Decided (Ashley, 26 Nov evening):** Lemon keeps the upland snow rise, and its rain gradient above the airport now comes from the 1280 m station, not the stakes.
- Station, 18 Jul-30 Sep 2026 (75 days): caught 506 mm against the airport's 300 (x1.69). Undercatch-corrected (SA, its own wind and temperature; airport's Jul-Sep catch 0.968), x1.91.
  ERA5 already rises x1.04 from 6 to 1280 m, so the rain multiplier at 1280 m is 1.84: a gradient of 0.00066 m-1 (0.00081 if the gauge is unshielded). The stakes' is 0.0012.
  `lemon1280/rain_grad.py`; `rain_grad: 0.00066` in domains/lemon_creek_grus.yaml (a47e72c). The rain rise falls from x1.52-2.54 to x1.29-1.85 by HRU, and the upland snow rise with it.
- One late summer, almost all rain; nothing on snow. domains/lemon_creek.yaml (one GRU) keeps the stakes' gradient until its forcing is rebuilt.
- The 32 x 15 run on the stakes' rain was stopped after 30 min (`runs/lemon_grus_snow/calibration_stakesrain_stopped`). The pair is rerun on the new forcing
  (`lemon_pair_rain.sh`, cheap_rain; old inputs in summa_inputs_stakesrain, old forcing in station_corrected_stakesrain), then the full calibration.

### The pair on the station rain (cheap_rain, 27 Nov)

Same search as cheap_adv, on summa_r10; the rise case searched 0.4-3. Discharge-stakes fronts (calibration KGE, stakes RMSE mm; held-out KGE, stakes mm):

| | Flat | Rise |
|---|---|---|
| near 290 mm | 0.651, 290; 0.547, 292 (trial 71) | 0.795, 291; 0.695, 302 (trial 69, balanced) |
| near 350 mm | 0.789, 351; 0.720, 402 (trial 94) | 0.824, 350; 0.739, 407 (trial 72) |
| balanced | 0.779, 316; 0.715, 356 (trial 59) | as trial 69 |
| upland multiplier | 3.2-5.0, 6 of 39 front members at the limit of 5 | 2.6-2.8 (limit 3) |

- At matched stake error the rise still fits discharge better, in calibration and held out: item 4 stands.
- The station rain fits worse than the stakes' rain did: the rise's balanced held-out KGE 0.695 against 0.771, stakes 302 against 270 mm. The search makes up the rain
  with upland snow (rise multiplier 1.85 -> 2.6; flat back at its limit), so the snow at the top HRU is about the same (2.6 x 1.85 = 4.8 against 1.85 x 2.54 = 4.7), but rain has no multiplier.
- The rise's front puts Ptarmigan's glacier snowfall at its lower bound (0.40-0.41 on three of four members), with Hugonnet's Ptarmigan error 19,000-21,000.
- One seed of a cheap search each.
