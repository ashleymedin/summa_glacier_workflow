# Slate Creek, 26 Nov: default runs and the deep thermal options

## Forcing
- NCAR single levels are complete to 2026-07 (2026-08/09 need `--source cds`).
- Pressure levels: 87 of 264 months (Oct 2004–Dec 2011) at 12:54, about 20 min a month, so about 2–3 days to go (retry.sh, `forcing/logs/levels_ncar.log`).
- Until then, `raw_data_test` links those 87 months and `slate_creek_2011.yaml` remaps them. The cold state is rebuilt from them too (`forcing_coldstate.log`).
- `slate_stream`: spin-up WY2005, calibrate WY2006–09, evaluate WY2010–Dec 2011.

## Fix
- Every Slate case scored reach 1 (Myrtle Creek), because `gauge_reach` defaulted to 1. It is now 3, the reach at the gauge (88c7131).
- The 25 Nov test numbers were Myrtle Creek's.

## Default parameters, at the gauge (`slate_default.py`, `default_scores.log`)
Each case was spun up with 30 cycles of WY2005 (`spinup.sh`), on summa_r10.

| deepTherml | KGE WY06–09 | KGE WY10–11 | T RMSE WY06–09 (K) | T RMSE WY10–11 (K) | T bias (K) |
|---|---|---|---|---|---|
| bedrockLyrs (slate_stream) | 0.44 | 0.29 | 3.39 | 3.13 | +1.7 / +1.4 |
| none | 0.45 | 0.31 | 3.22 | 3.14 | +1.6 / +1.5 |
| airTempGW | 0.45 | 0.31 | 3.22 | 3.14 | +1.6 / +1.5 |

Mean discharge is 0.4–0.55 of the gauge's (beta).

| month | May | Jun | Jul | Aug | Sep |
|---|---|---|---|---|---|
| Q sim / obs (m³/s) | 4.2 / 6.3 | 3.1 / 4.0 | 0.9 / 2.9 | 0.4 / 2.7 | 0.25 / 2.0 |
| T sim / obs (°C) | 0.8 / 1.2 | 9.3 / 6.5 | 13.8 / 9.4 | 10.6 / 8.1 | 5.1 / 4.6 |

- Precipitation is 390–530 mm a year (ERA5 × CHELSA).
- The model's runoff is 0.19–0.36 of it; the gauge's runoff is 0.30–0.71 of it (124–377 mm, WY2006–11).
- The aquifer is empty (2 mm) and baseflow is under 25 mm a year.
- So the summer flow is snowmelt and surface runoff only, and it runs dry and 3–4 K too warm in July–August.
- Water held above the frozen ground at 2–3 m evaporates instead of draining.

## Frozen ground (the 9 land HRUs, WY2006–11)
- Maximum thaw reaches the 1.25 m layer on the upper HRUs and the 2.0 m layer elsewhere.
  - The layers are coarse (1.0–1.5 m and 1.5–2.5 m).
  - It is too deep: published active layers near Coldfoot are 0.5–1 m (unburned Dall Creek 0.9–1 m, Rey et al. 2020 GRL; Dalton Highway MP 8–12, 0.5–1 m, AKDOT FHWA-AK-RD-10-06; from a web search, papers not yet read).
  - Coldfoot is a CALM site (southern Brooks Range foothills); its own record is still to fetch.
- Frozen all year below 2.0–3.25 m: permafrost in every HRU and every option.
- Under bedrockLyrs, the base at 25 m holds −0.7 to −2.7 °C.
  - It cools by 0.4–0.8 K over six years: WY2005, the spin-up year, is the warmest (−4.1 °C mean air, against −3.9 to −6.0 °C for WY2006–11).
- Under none, the soil base at 3.25 m swings from −2 to −6 °C year to year.
- The three options change the gauge's water temperature by at most 0.17 K.
  - airTempGW equals none, because the aquifer it warms is empty.
  - So the on/off test has to wait for a calibration that fills the aquifer.

## Cheap search (`cheap.sh`, `runs/slate_stream/cheap`, `cheap_evaluation`)
- 12 × 8, 4 ranks, discharge + water temperature, `--search domain` (calibrate.py ebdcfd4).
- Front of 17: KGE 0.52–0.58 and T RMSE 2.76–2.89 K on WY2006–09; held out, KGE 0.28–0.35 and 2.72–2.81 K.
- The members are nearly one parameter set:
  - upland snow multiplier 1.45–1.48 (limit 5);
  - aquiferBaseflowRate 0.0004–0.009 (default 0.1);
  - k_macropore 1e-4 (default 1e-3).
- Balanced trial 87: KGE 0.56 / 0.33, T RMSE 2.84 / 2.81 K, beta 0.78 / 0.58.
  - June now runs high (6.5 against 4.0 m³/s).
  - July–October is still a third or less of the gauge's (Aug 0.44 / 2.65, Sep 0.22 / 1.99, Oct 0.08 / 1.16 m³/s).
  - July is still 4 K warm (13.4 / 9.4 °C).

## Deep thermal on/off, trial 87 (`onoff.sh`, `onoff_score.py`, `onoff_scores.log`)
Each option runs on its own spun-up inputs.

| deepTherml | KGE WY06–09 | KGE WY10–11 | T RMSE WY06–09 (K) | T RMSE WY10–11 (K) |
|---|---|---|---|---|
| bedrockLyrs | 0.555 | 0.324 | 2.84 | 2.81 |
| none | 0.550 | 0.332 | 2.82 | 2.77 |
| airTempGW | 0.550 | 0.332 | 2.83 | 2.77 |

- The options still differ by under 0.04 K.
- The aquifer now holds 15–23 mm, against 2 mm at the defaults. Baseflow is still only 2–15 mm a year, so the groundwater's temperature barely reaches the stream.
  - airTempGW sets the temperature of the groundwater reaching the channel, so it can't matter at 2–15 mm a year.
  - scalarAquiferTemp stays at 0.01 °C here; it only evolves under aquiferTemp.
- Yearly ET is 250–320 mm of 450–650 mm precipitation, surface runoff is 110–275 mm, and baseflow is 2–15 mm.
- So the test can't decide anything on this basin until the model has a real groundwater flow in late summer.
  - The gauge's August–October flow (1–2.7 m³/s) has to come from groundwater draining through or under the frozen ground.
  - The model blocks that drainage at 2–3 m.

## Active layer
- At Coldfoot, a late-winter core gives an active layer of 63 cm, under 30–35 cm of organic soil (ERL 2018, doi 10.1088/1748-9326/aac4ad). Interior sites are 55–63 cm.
- The model thaws to the 1.25–2 m layer, about 2–3 times too deep.
- The model has no organic layer, and its 1.0–2.5 m layers are too coarse to resolve a 0.6 m active layer.

## Next
- Fixing the drainage is a structural change, not one the search can make:
  - finer, organic upper layers;
  - or a deeper or unfrozen pathway (a sub-permafrost or talik aquifer).
  - The user should decide between them.
- Then the full record once the levels finish.

## Which fix: the gauge's evidence (`evidence.py`, `evidence.log`)
- Winter flow is near zero (Jan–Apr medians 0–0.014 m³/s, 40–55% of days exactly 0), so no deep or talik aquifer feeds the creek all year. Caveat: an upstream spring could freeze into aufeis and release in June–July.
- After the melt the gauge recedes with an e-folding time of 15 days in July, rising to 21 days in September; the model's is 3–5 days. A shallow store is draining slower as the frost table deepens (Quinton & Pomeroy 2006; Carey & Woo 2001), and it is empty by late winter.
- The gauge rises strongly on summer rain (6 Jul 2010: 3.7 to 19.7 m³/s on 15 mm), and the model barely responds. Jun–Sep model ET (216–298 mm) about equals Jun–Sep rain (243–320 mm).
- This points to the shallow fix: an organic, finer upper soil with a shallower frost table, where the water flows laterally above the frozen ground. A deep pathway would give winter flow the gauge doesn't show.

## Test: lateral soil flow with the existing option (`slate_stream_lat`, bbLatflow)
- Case `slate_stream_lat`: slate_stream with `groundwatr: bbLatflow` (constant conductivity, aquifer and bedrockLyrs kept). Scripts `lat.sh`, `cheap_lat.sh`, `rerun_lat.sh`; calibrate.py `search_add` adds kAnisotropic (1–1000, log).
- Defaults: the same as bigBuckt (KGE 0.435 / 0.289, T RMSE 3.39 / 3.13 K).
- Cheap 12 × 8 search, seed 42: front of 4, KGE 0.50–0.55 and T RMSE 2.73–2.75 K; held out, 0.27–0.32 and 2.71–2.73 K. kAnisotropic drifted to 550–800.
- Trial 70 rerun: scalarSoilBaseflow is exactly 0 on every HRU and day.
  - groundwatr.f90 (lines 164–182) counts the saturated zone upward from the soil base only: if the lowest soil layer holds no liquid above field capacity, nothing drains laterally.
  - Slate's lowest soil layer (2.5–4 m) is frozen all year, so water perched on the frost table can never drain sideways. kAnisotropic does nothing.
  - qTopmodl shares the same scan.
- So the existing options can't represent supra-permafrost flow. That needs a code change: the saturated zone counted up from the frost table (the lowest thawed layer above frozen ones), not only from the soil base.

## Fix: lateral flow perches on an ice-held soil base (SUMMA d17918f8, entry -98, multi-calib 1b9d7f5b)
- groundwatr.f90's scan now steps up over ice-held layers (liquid at or below field capacity, liquid + ice above it) at the base before looking for the saturated zone. A dry, unfrozen base still stops it.
  - Not over glacier ice (nGlce = 0), so debris and the glacier runs don't change.
  - A column with no ice gives bit-for-bit the same result.
- Build `summa_perched` (worktree, branch perched-frost).
- The qTopmodl tests are bit-for-bit unchanged under ida and homegrown, both builds with -ffp-contract=off: wigmosta1999 exp1/exp2 (no ice), and reynolds Lumped/Distributed QTopmodel (ice fraction up to 0.68, frozen from the top).
- Slate trial 70 (bbLatflow cheap, kAnisotropic 687) on the new build (`rerun_perched.sh`, `evidence_lat70_perched.log`):
  - lateral flow 17–106 mm a year, Jun–Oct (Jul 0.7 mm/day);
  - Jul–Sep recession k 0.056 / 0.053 / 0.043 per day (gauge 0.068 / 0.056 / 0.048; before the fix 0.20 / 0.14 / 0.11);
  - Q Jul 2.04, Aug 1.02, Sep 0.49 m³/s (was 1.25 / 0.48 / 0.25); winter flow 0.04–0.05 (was 0.1–0.2);
  - KGE 0.553 / 0.351, T RMSE 2.53 / 2.49 K (was 0.549 / 0.322, 2.75 / 2.74).
  - ET is unchanged (250–325 mm), so the basin is still too dry overall.
- Next: `perched.sh`, a re-spin on the new build, the cheap search `cheap_perched`, and its evaluation.

## Cheap search on the perched build (`perched.sh`, `runs/slate_stream_lat/cheap_perched`)
- Re-spun on summa_perched; 12 × 8, seed 42, 12 parameters with kAnisotropic.
- Front of 4: KGE 0.48–0.52 and T RMSE 2.46–2.60 K; held out, 0.23–0.33 and 2.30–2.53 K. Before the fix the same search gave 2.73–2.75 / 2.71–2.73 K.
- kAnisotropic splits into 10–12 (trials 87, 89) and 760–830 (86, 93); upland snow multiplier 1.47–1.73.
- Volume is now nearly right on WY2006–09 (beta 0.92–0.95; 0.72–0.77 held out). The error is timing: May 3.1–3.9 against 6.3 m³/s, June 8.5–9.2 against 4.0, so melt about a month late; Aug–Sep still 0.5–1.3 against 2.0–2.7.

## Deep thermal on/off with lateral flow (`onoff_perched.sh`, `onoff_perched_score.py`, `onoff_perched_scores.log`)
| trial, deepTherml | KGE WY06–09 | KGE WY10–11 | T RMSE WY06–09 (K) | T RMSE WY10–11 (K) |
|---|---|---|---|---|
| 89 bedrockLyrs | 0.523 | 0.327 | 2.60 | 2.53 |
| 89 none | 0.512 | 0.335 | 2.61 | 2.54 |
| 93 bedrockLyrs | 0.480 | 0.260 | 2.46 | 2.31 |
| 93 none | 0.468 | 0.284 | 2.46 | 2.22 |
- Lateral flow is 30–130 mm a year; aquifer baseflow 0–11 mm a year.
- The options move the gauge's temperature by at most 0.09 K. They act through the frost table, so a year's lateral flow shifts by up to 35 mm.
- At Slate the deep thermal state doesn't move the gauge's May–Oct temperature. That says nothing about Wolverine's bedrock signal (streamtemp.tex fig:options: 1–2 °C winter and shoulder water under bedrockLyrs, unlike aquiferTemp's smooth lag), which came from aquifer baseflow leaving at the warm bedrock base.
  - Slate can't show it: the bedrock is -0.7 to -2.7 °C, so groundwater would be floored at freezing; aquifer baseflow is 0–11 mm/yr; the creek stops in winter; temperature is recorded May–Oct only.
  - The perched build includes entry 97 (e856ed0a): bedrockLyrs groundwater now leaves at the deepest soil layer, not the bedrock base, so there the bedrock acts only by conduction. The summa_r10 bigBuckt test still had the base rule.
  - Soil lateral flow carries each layer's own temperature to the channel (run_oneGRU.f90, mLayerColumnOutflow), so the perched flow brings the thawed soil's heat.
  - deepTherml was switched for all HRUs, the stream HRU included.

## Coldfoot SNOTEL (958, 326 m, 1 km from the gauge area) against HRU 7 (435 m, evergreen needleleaf)
Data: `data/domain_SlateCreek/observations/snotel/coldfoot_958_daily.json` (AWDB REST: SWE, depth, precipitation, air, soil at 5/20/50 cm). Scripts: `snotel_compare.py`, `snow_depth.py`, `snow_budget.py`, `snowflux.py`.
- **Air:** the forcing at HRU 7 is 1.1–1.5 K under the SNOTEL in Mar–May; about 0.7 K of that is the 110 m of height.
- **Precipitation:** Oct–Mar snowfall at defaults (77–182 mm) matches the SNOTEL gauge's precipitation (69–206 mm), and the SNOTEL keeps nearly all of it as Apr 1 SWE.
- **Snow:** the model's HRU 7 holds 3–20 cm of snow at defaults against 19–63 cm, and Apr 1 SWE 15–88 mm against 58–229. Density is right (165–250 kg/m³).
- **Where the snow goes:** trial 89 (`snowflux.sh`) loses 69–115 mm of each winter's snowfall (45–52%) to canopy sublimation at HRU 7, with 0–3 mm unloaded.
  - Even the barren HRUs 8 and 9 lose 37–54 mm (about 20%).
  - The cause is snowUnloadingCoeff = 0 (template default). Temperature unloading needs -3 °C, rare in a Coldfoot winter, and wind unloading needs canopy wind.
- **Soil:** at 5–50 cm the model is -15 to -17 °C Dec–Mar and -9 °C in April; the SNOTEL soil is -1.6 to +0.6 °C. Thin snow gives no insulation.
  - The melt is 12–27 days late at HRU 7 with less SWE than the SNOTEL, plausibly because of the cold content of that ground and the colder spring air.
- So the late melt, deep cold ground and dry summer may all trace back to too little snow insulation. SNOTEL is in a clearing, so some forest loss is real (boreal interception sublimation is commonly 13–45% of snowfall).

## Cheap search with GRACE and the canopy snow (`cheap_snow.sh`)
- Targets: discharge, water temperature, GRACE TWS (domain mean, calibrate.py 95996bb). Search adds snowUnloadingCoeff (0–1.5e-6 s-1) and refInterceptCapSnow (1–10).
- Front (36 trials): KGE 0.33–0.59 cal / 0.13–0.35 held out; T 2.41–3.14 K; GRACE RMSE 18–42 mm. Against cheap_perched the best KGE rises 0.52→0.59 (held out 0.33→0.35) at the same T.
- Every front trial turns unloading on (snowUnloadingCoeff 0.7–1.2e-6 s-1, refInterceptCapSnow 5–10).
- **GRACE fights discharge through frozenPrecipMultip** (r = 0.97 with GRACE RMSE, 0.87 with KGE): more snow helps KGE and T, and hurts GRACE.
- Reruns (`rerun_snow.sh`, `snow_check.py`) of 95 (best KGE, multiplier 1.39) and 79 (best GRACE, 0.82), WY2006–11:
  - 95: canopy sublimation 21–29% of Oct–Mar snowfall; peak SWE 71–231 mm against SNOTEL 64–262 (80–110%); depth 75% of SNOTEL. 79 holds half the SNOTEL SWE.
  - Melt-out still 12–28 d late (95) and 8–26 d (79), so the late melt is not the amount of snow.
  - Soil at 5–50 cm Dec–Mar: 95 -9 to -13 °C, 79 -12 to -16 °C, SNOTEL -1.6 to +0.6. Proper snow helps only ~3 K.
    - Under 31 cm of snow (Jan 2009) the top soil holds 0.08 liquid + 0.17 ice; it drains to ~0.21 by September, so there's little latent heat for a zero curtain. SNOTEL's 50 cm is still +0.6 °C in December.
  - Domain storage seasonal amplitude (monthly means): 95 141 mm (peak May, trough Aug), 79 66 mm; GRACE 61 mm (peak May–Jun, trough Oct).
  - So GRACE's amplitude wants half the SNOTEL snow. The mascon cell (~300 km) averages the lower-snow Yukon Flats and damps the cycle; its timing (later trough) is the more usable part.

## Wolverine winter water temperature
- USGS 15236900 records water temperature only from late April to November (no winter instantaneous values either).
- Lemon Creek (maritime, glacierized, USGS 15052000, 2018–2026): Dec–Mar mean 0.4–0.75 °C, 90th percentile 0.9–1.8, 10th 0. That is nearer airTempGW's or entry 97's winter (0.3–1.4 °C) than the old bedrock-base rule's flat 1.8–1.9 °C.

## Added-data (SNOTEL) against general (MODIS, GRACE) snow targets, 30 Nov (scratch/2026-11-30)
- New: `acquire_snotel.py` (AWDB SWE, kg m-2), `acquire_modis_snow.py` (MOD10A1F CGF, fSCA = 1.45 NDSI - 0.01, pixels with a clear view <= 5 d, days with >= 70% seen; Slate 4850 of 8035 days, none in Dec-Jan); calibrate.py targets `snotel_swe` (scalarSWE at HRU 7, KGE) and `modis_sca` (scalarGroundSnowFraction, domain, RMSE); `--targets`.
- Three 12x8 searches on slate_stream_lat (perched build), all with discharge and water temperature:
  | third target | best KGE | front's snow multiplier | best-third-target multiplier |
  |---|---|---|---|
  | GRACE (cheap_snow) | 0.59 | 0.82-1.41 | 0.82-0.88 |
  | SNOTEL SWE (cheap_snotel) | 0.59 | 1.41-1.80 | 1.79 (SWE KGE 0.88) |
  | MODIS SCA (cheap_modis) | 0.59 | 0.89-1.43 | 0.89-0.92 (RMSE 0.175) |
- All three turn unloading on (0.6-1.35e-6 s-1).
- Melt-out (basin SCA < 0.5, `melt_dates.py`): MODIS Apr 29-May 25; trial 95 (x1.39) 10-31 d later, trial 79 (x0.82) 5-27 d later. Snow-on within 0-14 d.
  - So MODIS asks for less snow to melt sooner, and GRACE for a smaller seasonal swing; SNOTEL says the amount is right at ~1.4-1.8. The late melt is energy, not mass.
- Lesson for the general setup: an amount-free target (MODIS timing) and a regional storage target (GRACE) both bias the snow multiplier low while melt is late; fix melt energy first (spring air 1.1-1.5 K under SNOTEL, cold soil, forest albedo/shading) or the general calibration trades snow amount for timing.

## Why the melt is late: canopy shading (30 Nov, scratch/2026-11-30)
- Trial 95 energy rerun (`rerun_energy.sh`), Apr-May with snow on the ground: solar absorbed by the snow is 1 W/m2 at forest HRU 7 and 13-14 W/m2 at the upland mixed-tundra HRUs (2/3 of the basin); their canopies absorb 136-155.
  - Mixed tundra (MODIS class 19) is HVT 2.0 / HVB 0.2 m in TBL_MPTABLE, so 0.5-0.8 m of snow never buries it.
  - canopySrad BeersLaw uses gProj/cos(zenith) for diffuse light as well as direct, so at 67 N in spring even a sparse canopy is nearly opaque.
- Per-HRU melt-out in trial 95: forest (435-518 m) late May-early June, uplands (700-1000 m) mid-late June.
- Reruns of 95 on changed inputs (`rerun_canopy.sh`, inputs_*), basin melt-out lag behind MODIS (`melt_dates.py`):
  | inputs | lag (d), 2006-11 | upland snow solar Apr-May (W/m2) |
  |---|---|---|
  | template | 10-31 (mean 23) | 13-14 |
  | canopySrad noah_mp | 4-24 | 31-32 |
  | mixed tundra 0.5/0.05 m | 5-30 | 34-35 |
  | both | 2-24 (mean 11) | |
- Forest HRU 7 snow still gets 1-2 W/m2 (class 1 LAI 4-5; Coldfoot spruce is open woodland). MODIS under-sees snow beneath forest canopy, so some of the remaining lag may be the observation.
- Scores at trial 95's fixed parameters drop (KGE 0.35 -> 0.30-0.32 held out); judging needs a recalibration on the new structure.
- Both are template choices (tests/wolverine/summa_inputs): Wolverine/Gulkana's lowest HRUs are mixed tundra too.

## Recalibrated on the canopy fix, 1 Dec (case slate_stream_canopy, scratch/2026-12-01)
- slate_stream_canopy = slate_stream_lat + canopySrad noah_mp + mixed tundra 0.5/0.05 m (`canopy_height` in build_cases), started from lat's spun-up state. Same three 12x8 searches (`../2026-11-30/canopy_searches.sh`, `fronts.py`):
  | third target | best KGE (lat -> canopy) | its multiplier | best-third-target multiplier (lat -> canopy) | third-target score |
  |---|---|---|---|---|
  | GRACE | 0.59 -> 0.60 | 1.40 | 0.85 -> 1.00 | RMSE 18 -> 26 mm |
  | SNOTEL SWE | 0.59 -> 0.60 | 1.40 | 1.80 -> 1.84 | KGE 0.88 -> 0.90 |
  | MODIS SCA | 0.59 -> 0.64 | 1.40 | 0.90 -> 1.04 | RMSE 0.175 -> 0.118 |
- MODIS now fits a third better and no longer pulls the multiplier under 1, but it hardly separates amounts (RMSE 0.118 at x1.04, 0.136 at x1.4): it constrains timing, not amount. SNOTEL still wants ~1.8x what MODIS does; at x1.84 discharge KGE falls to 0.02-0.35.
- Water temperature is 0.2-0.3 K worse at the same KGE (2.75-2.94 K near KGE 0.6, against 2.41-2.81). Not yet diagnosed.
- Fronts also hold x3.4-4.1 trials (KGE < -1) that win only on water temperature.
- Melt-out lag behind MODIS (`rerun_fronts.sh`, `melt_dates.py`), 2006-11:
  | trial | multiplier | lag (d) | mean |
  |---|---|---|---|
  | modis 61 (best KGE 0.64) | 1.40 | 4, 23, 7, 8, 17, 2 | 10 |
  | modis 95 (best SCA) | 1.03 | 1, 22, 2, 5, 13, 0 | 7 |
  | snotel 21 (best KGE) | 1.41 | 5, 23, 7, 8, 17, 2 | 10 |
  | snotel 60 (best SWE) | 1.84 | 8, 24, 12, 14, 19, 3 | 13 |
  | grace 83 (best KGE) | 1.40 | 4, 23, 6, 7, 17, 2 | 10 |
  | grace 70 (best TWS) | 1.00 | 1, 22, 2, 5, 14, 1 | 8 |
  - Was mean 23 d on the template. Doubling the snow moves melt-out only ~5 d, so timing is energy and amount is nearly free of it.
  - What's left is the early years: MODIS Apr 29 (2007) and May 3 (2010), model May 16-23 in every trial. The model's melt-out spans 2 weeks over 6 years, MODIS's 4. Suspects: spring air bias (~0.5-1.5 K cold vs SNOTEL), forest HRU 7 still shaded (class 1 LAI 4-5), MODIS under-seeing snow under forest.
  - Snow-on: model up to 26 d early in some autumns (2007, 2008).
- read_force: slate_stream_lat, _lat_none and _canopy (untracked, so d1e8240 missed them) ran readPerStep; set to readFullSeries 1 Dec. Trial 95 rerun is bit-identical (SWE max diff 0), so every result above stands.

## The canopy fix split, short tundra the default, setup searches (1 Dec afternoon, SUMMA 8b9070dc in summa_slate)
- `canopySrad noah_mp` calls Noah-MP's `radiation`, which also sets the snow albedo (its own aging) and the glacier ice albedo: SUMMA's albedo and the calibrated albedoMax/albedoDecayRate stop acting. Split on trial 61 (`../2026-12-01/canopy_split`): melt-out lag noah_mp short 10 d, noah_mp tall 13, CLM_2stream short 15, BeersLaw short 16; held-out KGE 0.40/0.32/0.39/0.43, water T 2.89/2.88/2.87/2.62 K.
- Paper-1 balanced trials (`../2026-12-01/canopy_default`, score.py), KGE / balance RMSE: W general 454 0.853/413 -> short 0.856/413, noah_mp 0.785/669; W added 420 0.886/424 -> 0.875/424, 0.820/538; G added 440 0.832/394 -> 0.820/394, 0.823/423; G general 465 (no tundra) noah_mp 0.809/513 vs 0.804/498.
- Default now: mixed tundra 0.5/0.05 m, mHeight 2.0 (set_default.py, 2f5163f), Beer's law kept. build_cases `canopy_height` sets mHeight too. summa's gulkana_wolverine test and summa_test_cases not yet updated.
- Case slate_stream_short (coldState from slate_stream_canopy, mHeight 2.0). Searches mc_added (discharge, T, snotel_swe) and mc_general (discharge, T, modis_sca), 12x8 seed 42 (`../2026-12-01/slate_setups`), picks by pick.py (KGE >= 0 only).
- Water temperature (trial 61 on short, `slate_temp/inflow.py`): July lateral inflow 7.2-8.5 C (gauge 9.4), each reach +4.5-5 K to 11.8-13.1 C, above the daily mean air 11.2 C. Jul-Aug bias 3.5 K on days with <40% of the gauge's flow, 1.6 K on days with the full flow: half the summer flow and an unshaded stream HRU. May -1.0 K now vs -0.3 K on 1b9d7f5b (under-ice 3441fd3a or gwTemp).
- Later 1 Dec: decisions taken (short tundra + Beer's law default, propagated; paper 1 stays 2.0 m). Water temperature lines started on trial 35: canopy interception evaporates most July rain on ERA5's daily drizzle (refInterceptCapRain 0.2: RMSE 2.66 -> 2.42 K); SUMMA stream-shade (a700ac5c) shade 0.5 -> 2.00 K, with interception 0.2 -> 1.78 K. August flow still 0.3 vs 2.7. See `../2026-12-01/HANDOFF_slate.md`.

## Added-data setup on all six years (1 Dec night, `../2026-12-01/slate_full`)
- Shade and water temperature on hold (user) until discharge and snow improve. Search `mc_added_full`: Oct 2005-Dec 2011 all calibrated, targets discharge + SNOTEL SWE, refInterceptCapRain [0.05, 1] added; 16x10, 141 trials done, front of 11.
- Six-year scores (KGE Q / KGE SWE / T RMSE): old trial 35 0.48 / 0.72 / 2.67 K; 136 (best Q, multiplier 1.21, rain store 0.30) 0.56 / 0.58 / 2.89; 147 (balanced, 1.76, 0.95) 0.50 / 0.83 / 2.83.
- Melt-out lag behind MODIS 15 d (35), 12 (136), 14 (147). Spring peak dates are now 0-4 d of the gauge except 2010 (gauge Jun 3, model May 21-23); 147 overshoots peaks by 20-50%.
- Aug-Oct flow is 0.3-0.55 m3/s against 1.2-2.65 in every trial (`timing.py`), and the model's rain peaks are flashier than the gauge's (20-29 vs 9 rises >50%). The missing late-summer flow is a slow store, not a parameter.

## Where the thawed ground ice goes (1 Dec night, `../2026-12-01/slate_store`)
- Trial 136 rerun with the soil budget (`budget_rerun.sh`, `budget.py`): upland soil ice falls ~260 mm Apr-Sep (1598 -> 1336 kg m-2) and soil liquid rises the same (609 -> 871); August alone stores +1.7 mm/d, about the gauge's whole August flow (1.2 mm/d).
- Thaw reaches 2.5-4 m in mid-August. The 1-2.5 m layers hold liquid 0.15-0.16, at or under field capacity 0.165 (loam), and bbLatflow drains only water above field capacity. The thawed ice stays put and refreezes in autumn. Aug-Sep lateral 0.2 mm/d, ET ~80% of summer rain.
- Upland fieldCapacity 0.10 on 136 (`fc_rerun.sh`): Aug/Sep/Oct 0.44/0.42/0.46 -> 0.87/1.29/3.01 m3/s (gauge 2.65/2.00/1.20), May 5.95 -> 3.50, June 2.69 -> 5.57; the store drains, a month late. 0.06 fails paramCheck (below theta_res 0.078).
- Search `mc_added_fc` (`search.sh`): mc_added_full with fieldCapacity@upland [0.08, 0.2] in search_add, so the other parameters can rebalance.
- mc_added_fc done (160 trials, 21 on the front). Every top trial picks fieldCapacity@upland 0.095 and kAnisotropic 45, k_macropore 2e-5, snow x1.57-1.59. Reruns (`rerun.sh`), six-year scores Q KGE / SWE KGE / MODIS RMSE / water T RMSE (T not fitted):
  | trial | Q | SWE | SCA | T |
  |---|---|---|---|---|
  | 136 (mc_added_full best Q) | 0.56 | 0.58 | 0.15 | 2.89 K |
  | 121 (best Q) | 0.77 | 0.88 | 0.17 | 2.13 K |
  | 154 (balanced) | 0.71 | 0.88 | 0.17 | 2.01 K |
- Monthly flow May-Oct, gauge 6.20/4.02/2.95/2.65/2.00/1.20; 121 6.12/3.77/3.07/2.53/2.01/1.11; 154 4.88/4.58/3.26/2.61/2.05/1.17. Upland lateral flow Aug 1.16 mm/d (was 0.22). The late-summer store is fixed.
- Still wrong: Aug-Oct rain peaks now too damped (2 rises >50% vs gauge 9, was 29); melt-out 15 d late (12 on 136; more snow); 2006/2009 peaks overshoot; the gauge's early-May rise is missed. Water T summer still +2-3 K. Figure `slate_fc.pdf` (`slate_full_before.pdf` for 136/147).

## Why the melt is still late after the field-capacity fix (2 Dec, `../2026-12-02/slate_melt`)
- Per HRU (`hru_meltout.py`, trial 121): the forest HRUs 1, 4, 7 (435-518 m) melt out last, after the 700 m tundra; HRU 7 runs 18-30 d behind the Coldfoot SNOTEL (326 m, a clearing). Its peak SWE matches the SNOTEL's (80-267 against 64-262 mm), so mass is right.
- Forest snow energy (`rerun_energy.sh`, `energy.py`, `hru7.py`): class 1 LAI is the MODIS table's 4.0 all year (`LAI_method monTable`); under Beer's law the snow gets 0.8 of 207 W/m2 solar Apr-May and melts on 13 W/m2 of canopy longwave. LAI 1 or 2 (`rerun_lai.sh`) trades that longwave for solar (LAI 1: 12 W/m2 solar, 0.5 longwave) and lets more snow through, so the forest melts 2-9 d later.
- Air: the forcing at HRU 7, carried to 326 m at 6.5 K/km, is under the SNOTEL by only 0.4 K in April and 0.7 K in May (the larger gap of SUMMA's daily airtemp output is the day window). `snotel_tcorr.py` adds the monthly offset (RH kept): melt-out moves 1-2 d, at twice the offset 1-3 d.
- Albedo: `albedoMinSpring` is the 0.65 default, equal to albedoMinWinter, so melting snow never darkens below 0.65; it is not searched. 0.5 or 0.4: 0-8 d (mostly 1-2).
- Spring snowfall: Apr 1-May 20 the tundra HRU 5 snows on 11-19 days (> 1 mm), 35-88 mm, against the SNOTEL's 4-13 days and 13-53 mm, since the x1.59 multiplier also scales ERA5's frequent spring snow. Halving Apr 1-Jun 15 precipitation (`spring_ppt.py`): 0-3 d.
- Where the energy goes (`budget_melt.py`): from Apr 1 to melt-out the snow surface gains 57-110 MJ/m2 but the melt takes 23-95; 10-39 MJ/m2 (2-8 W/m2) more is gone, nearly all into soil at -11 to -14 C (SNOTEL soil -1.6 to +0.6 C). In 2007 the soil took more than the melt. Sublimation takes 30-49 mm on the tundra, 1 mm under the forest.
- Snow conductivity fixed at 0.1 (smnv2000, against Jordan's 0.16-0.2 at this density; taiga depth hoar 0.05-0.15, Sturm et al. 1997): soil 3-4 K warmer (-7 to -10 C) but melt-out only 1-3 d earlier.
- All levers together (LAI 2, conductivity 0.1, albedoMinSpring 0.5, SNOTEL air): 1-11 d earlier, mostly 2-5. 2007 still melts out May 22-27.
- Six-year scores at trial 121's parameters (`scores.py`; Q KGE / May-Jun KGE / SWE KGE / SCA RMSE / T RMSE): 121 0.766/0.622/0.880/0.166/2.13; conductivity 0.1 0.775/0.643/0.913/0.154/2.41; SNOTEL air 0.779/0.640/0.885/0.163/2.07; combination 0.756/0.648/0.867/0.151/2.41; LAI 1 0.714/0.553/0.753/0.180/2.05.
- The MODIS lag overstates the delay. In 2007 MODIS has the basin going 0.92 -> 0.29 between Apr 20 and May 4, but the gauge stays under 0.1 m3/s until May 10 and peaks May 24, as the model does; the gauge's spring peaks fall May 23-26 in five of six years, on the model's. MODIS likely misses snow under the forest (35% of the basin). Where the gauge rises early (2008, 11 m3/s on May 14), 121 is 4-10 d late and the combination matches.
- Search `mc_kfix` (`search.sh`): case slate_stream_kfix (slate_stream_short's inputs, thCondSnow smnv2000), mc_added_fc's search plus fixedThermalCond_snow [0.1, 0.35] and albedoMinSpring [0.4, 0.65]; 16x10, seed 42.
  - The whole front takes conductivity 0.104-0.105 (the bottom of the range) and albedoMinSpring 0.52; also faster albedo decay (2.8-4.1e5 s against 8.3e5), kAnisotropic 212-217 (was 45), upland field capacity 0.087, no macropores, snow x1.59.
  - Reruns (`rerun_kfix.sh`), six years, Q KGE / May-Jun KGE / SWE KGE / SCA RMSE / T RMSE (T not fitted):
    | trial | Q | May-Jun | SWE | SCA | T |
    |---|---|---|---|---|---|
    | 121 (mc_added_fc best Q) | 0.766 | 0.622 | 0.880 | 0.166 | 2.13 K |
    | 160 (best Q) | 0.788 | 0.653 | 0.913 | 0.139 | 2.58 K |
    | 150 (balanced) | 0.780 | 0.671 | 0.914 | 0.135 | 2.64 K |
  - Basin melt-out after MODIS: 121 10, 27, 14, 14, 21, 2 d (mean 14.7); 160 6, 23, 12, 6, 19, 1 (11.2); 150 10.8. HRU 7 melts 2-5 d earlier.
  - Monthly flow May-Oct, gauge 6.20/4.02/2.95/2.65/2.00/1.20; 160 6.82/2.93/2.56/2.46/2.29/1.34. The early-May rise is caught, but the June recession falls too fast and Sep-Oct runs high.
  - Water temperature 0.45-0.5 K worse: the earlier melt opens the reach about two weeks before the gauge warms (late May-June).
  - Figure `../2026-12-02/slate_melt/slate_kfix.pdf` (121, 160, 150).
- Rain peaks: on 121 rain gives no surface runoff and no lateral response (7 mm days, Aug 2008); qSurfScale 5 or 20 changes nothing (KGE 0.764/0.766), the root zone never near full. The rain soaks into the thawed mineral column.
- Soil conductivity: funcSoilWet takes the mineral value from sand and clay, 7.7 W/m/K at sand 0.44 (thCond_soil unused). mixConstit with thCond_soil 1.5 (`rerun_mix.sh`, `thaw.py`): thaw 1.5-2.5 m against 2.5 m every year (Coldfoot 63 cm); scores 0.753 / SWE 0.885 / T 2.26 K. Mineral conductivity alone can't make a 63 cm active layer; an organic layer is what's left for the cold ground, the late melt and the damped rain peaks.
