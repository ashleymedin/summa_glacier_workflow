# River-ice breakup (Salcha, Matanuska), 23 Dec 07:15 JST

Laptop goes offline and on battery about now. Nothing of this work runs on it.
Plan doc: https://claude.ai/artifact/HSQWz6L7VgumsapEBSLpJJ. Earlier notes: `../2026-12-21/HANDOFF_breakup.md`, `../2026-12-22/HANDOFF_matanuska.md`.

## Update, 23 Dec 19:40 JST: Salcha searches done (replaces "Running" and Next 1-3 below)
- Job 22906662 finished, searches and evaluations; results in `runs/salcha_general_valley/{r16,r16_s43}` and `*_evaluation/evaluation.csv`.
- Best discharge NSE, WY2006-15 / after: seed 42 trial 467 0.32 / 0.52; seed 43 trial 427 0.62 / 0.45. The seeds disagree on the soil (macropore conductivity 5e-3 against 6e-6 m/s), and seed 42 was still improving at the end.
- Seed 42's 467 warms the ground at 3 m from -0.6 C (Sep 2006) to +2.2 C (Sep 2015). Seed 43's 427 keeps it frozen, -0.75 to -0.2 C, but gives 0.71 of the gauge's flow volume.
- **Winter flow is too low in all picks** (427: Jan-Mar 3.7, 1.4, 0.6 m3/s against 8.1, 6.4, 5.5): the aquifer holds under 0.5 mm, so it empties as fast as it fills. NSE does not see it.
  Offline (`salcha/aquifer_offline.py`), 427 with aquiferBaseflowExp 3 and aquiferBaseflowRate 3.88e-6 gives 9.5, 6.5, 4.6 m3/s for 0.03 less NSE. Reruns: labels `aspect` (control) and `slowaq`; read with `salcha/winter_check.py`.
- Two-rank mpiruns were all pinned to cores 0 and 1 of the node. Fixed in the repo's `env.anvil.bash` (267080f), copied to Anvil 23 Dec 10:02 EST with the user's OK, before the queued glacier jobs start.
- The laptop's `summa_breakup` is rebuilt at 9e42daf1.

### Breakup over WY2005-26, trial 427 with the slow aquifer (`salcha/breakup_years.py`, `breakup_score.py`; runs in `breakup_slowaq`)
- SUMMA confirms the slow aquifer: Jan-Mar 7.5, 4.7, 3.4 m3/s, NSE 0.612 against 0.625. Land aspect changes NSE by under 0.01.
- Day the ice leaves against the last ice-affected day at the gauge, 22 springs:

| ratio | bias, days | MAE | correlation |
|---|---|---|---|
| off | -11.8 | 14.2 | 0.76 |
| 0 | -18.2 | 20.7 | 0.57 |
| 0.5 | -12.1 | 12.2 | 0.77 |
| 1 | -11.2 | 12.9 | 0.73 |
| 1.5 | -11.3 | 13.2 | 0.76 |

- Too early with breakup off too, so do not pick a ratio from this. Ratio 0 also piles ice, to 60 m. **Cause found and fixed 24 Dec (SUMMA 170fff09):** the new cover's own friction raised the stage 2-5 mm and that broke it, about every 3 h all winter; the ice stacked under the first covered reach downstream. Only the rise from more flow counts now (`scalarStreamFrzFlow` replaces `scalarStreamFrzStage`). Rerun over 22 springs: 2.3 m at most at every ratio; bias -11.8 (off), -11.6, -11.2, -11.1, -10.2 days, MAE 14.4, 12.1, 11.5, 13.9, 13.4 at 0, 0.5, 1, 1.5. The table above is from before the fix.
- The USGS date may be late: where APRFC has a date (7 springs) it is 0-10 days earlier, 5 on average.
- **Snow is a quarter of the observed** (`salcha/snow_amount.py`): mean yearly peak 35 mm, against SWEML 141 and SNOTEL 113 and 154. The search scores SWE by correlation only, so it cut snowfall to 0.54.

### Same pick with snowfall multiplier 2, rain 1 (`breakup_snow2`, rerun label `snow2`)
- Snow peak 171 mm (observed 113-154), so 2 is somewhat too much.
- **Breakup: off +9.7 days, MAE 12.6; ratio 0.5 -2.0 days, MAE 6.4**, correlation 0.62 and 0.65. The ice run now happens in 21 of 22 springs. Only off and 0.5 were run. **Those two are from before the fix of 170fff09.** With it (`../2026-12-24/breakup/snow2_fixed.txt`): bias +10.7 (off), +0.2, +1.2, +3.5, +6.1 days and MAE 12.8, 5.5, 5.8, 6.4, 8.2 at 0, 0.5, 1, 1.5, correlation 0.61-0.69; ice runs in 174-191 of 220 reach-springs. Ratios 0 to 1 cannot be told apart yet.
- Flow gets worse, NSE -0.63: April and May 42 and 246 m3/s against 16 and 99, volume 1.15. The breakup timing rests partly on this too-large flood. The soil was fitted to the thin snow, so it needs a new search.
- **The ground thaws: 3 m goes from 0.2 C (Sep 2006) to 5.6 C (Sep 2015)**, area frozen there 0.80 to 0.07; with thin snow it stays frozen. Same fault as the spin-up. Find its cause before a new search, or the search will trade snow against permafrost.

### Salcha added (user, 24 Dec: snow scored as in Slate added)
- New case `salcha_added_valley`: `salcha_general_valley` with SNOTEL 951's SWE by KGE at HRU 10 for SWEML's correlation, and Jorgenson permafrost. Forcing is `station_corrected` (24 Dec evening, below) and snow conductivity strm1997; Slate added also has wet days from Bettles and a fixed 0.06.
- 951 (Teuchet Creek, 475 m) is 5 km outside the basin; HRU 10 is the nearest valley floor, 499 m, open ground (`salcha/snotel_hru.py`). 952 (850 m, 10 km out) has almost no SWE in WY2014-24, so it is not used.
- `general` keeps its targets: it already matches Slate general. Jobs file `salcha/r16_salcha_added_valley.jobs`, **not submitted**.

### Ground warming, first findings
- Snowfall x2 raises the yearly mean temperature at the top of the soil from about -1 to +2.6 C (basin mean, WY2006-15; air -1.8 C). The permafrost map's ground surface is about -2 C on the upper HRUs. The top soil is only -2.4 C in January with that snow, against -10.5 C with the thin snow.
- **The forcing air is too warm**: +1.9 C a year at SNOTEL 951 (+2.5 in January), +0.9 C at 952, WY2005-15, HRUs within 25 m of the stations' heights. Not enough alone to explain it.

- One change at a time on `snow2` (rerun labels `snow2_cold`, `snow2_jrdn`), basin means, WY2006-15:

| | thin snow | snow2 (strm1997) | air -1.4 C | snow jrdn1991 |
|---|---|---|---|---|
| top of soil, January, C | -8.6 | -2.0 | -1.8 | -5.6 |
| 3 m, yearly mean, C | -1.9 | 0.8 | 0.5 | -0.6 |
| 3 m, Sep 2015, C | -0.2 | 5.5 | 4.0 | 1.3 |
| area frozen at 3 m, Sep 2015 (0.80 at the start) | 0.86 | 0.07 | 0.09 | 0.75 |

  The ground is most sensitive to snow conductivity. Colder air helps little, because more precipitation falls as snow (peak 194 mm). Flow stays poor in all (NSE -0.6 to -1.5): soil fitted to thin snow.
  The cold run changed air temperature only, not humidity or longwave; its forcing copy is deleted (subtract 1.4 K from airtemp to remake it).

### Ground warming, checks 1-4 (24 Dec, overnight; scripts in `scratch/2026-12-24/ground`)
Salcha on strm1997, trial 427 with snowfall x1.65 (peak 135 mm, as observed) and the slow aquifer; Slate is slate_added trial 477 (fixed snow conductivity 0.06) against the soil at Coldfoot SNOTEL 958.

**Main finding: `thCondSoil funcSoilWet` misapplies Johansen (1975).** Its ice exponent is porosity minus liquid, so air-filled pores count as ice; its water exponent is always the full porosity; and frozen soil keeps the logarithmic Kersten number. Thawed peat comes out at 0.74 W/m/K against 0.48 (Johansen) and 0.28 (Cote-Konrad), so summer heat enters too easily.
Branch `soil-conductivity` (worktree `../summa_soilk`, 5e3aeab9, **not merged**) adds `johansen75` and `coteKon2005`; `funcSoilWet` is unchanged to rounding on gulkana_wolverine, WY2016.

| Salcha | funcSoilWet | johansen75 | coteKon2005 | johansen75, air -1.4 | coteKon2005, air -1.4 | johansen75, bedrockLyrs | johansen75, both |
|---|---|---|---|---|---|---|---|
| 3 m, Sep 2015, C | 5.0 | 1.95 | 1.1 | 1.25 | 0.8 | 0.9 | 0.7 |
| area frozen at 3 m (0.80 at the start) | 0.27 | 0.63 | 0.80 | 0.78 | 0.80 | 0.75 | 0.78 |
| NSE, parameters not refitted | -0.07 | -0.17 | -0.21 | -0.56 | -0.59 | -0.18 | -0.55 |

| Slate minus Coldfoot, 5 / 20 / 51 cm, C | funcSoilWet | johansen75 | coteKon2005 |
|---|---|---|---|
| June-August | 3.0 / 1.6 / 1.1 | 3.1 / 0.65 / -0.26 | 3.1 / -0.74 / -1.9 |
| December-March | -2.2 / -2.2 / -1.8 | -2.5 / -2.6 / -2.2 | -3.3 / -2.8 / -2.0 |

1. Snow amount: not the cause; at the observed amount 3 m still reaches +5.0 C.
2. Summer heat into the ground: the cause, through the conductivity above.
3. Heat carried by water: small (2-5 MJ/m2 a year against 4-13 conducted).
4. Warm air: Salcha only. +1.9 C at SNOTEL 951, +0.9 C at 952; Slate -0.4 C with its HRU 109 m above the station, about right (`air_bias.py`). With johansen75 and colder air every HRU above 500 m stays at or below 0 C at 3 m to 2015, though its ice still shrinks.
- Still warm: the forest below 600 m, +3.0 C at 3 m in 2015 (johansen75, colder air). The map starts it at about +0.1 C, 34% permafrost.
- bedrockLyrs changes little above 600 m and takes about 1 C off the low forest.
- Slate's soil is too cold in winter with every choice, and a little colder with the new ones. Its forcing air is about right, so that is a separate error.
- Checked constants: Cote-Konrad thawed values, and frozen 0.85 (silt, clay) and 0.25 (peat). Frozen sand 0.95 is from memory; no soil here uses it.
- The spin-up warming to 4-9 C under "Watch out" was with funcSoilWet; not repeated with the new choices.

### Next, replacing the list at the end
0. **Decided 24 Dec (user).** Johansen is a fix, not a new choice: `funcSoilWet` itself is corrected (summa 362221aa, entry -113, merged into multi-calib, `summa/bin` rebuilt; on develop as dcd47cb0 and merged into `dynamic-breakup`; not on Anvil). `johansen75` and `coteKon2005` are gone; tables above with those names are from the test build. The corrected `funcSoilWet` matches the `johansen75` run to rounding (Slate 477).
   **Air: one rule for every added-data setup**, not a Salcha fix (README step 6): forcing corrected to the basin's stations by the `forcing` step, SNOTEL where there is no weather station, relative humidity kept. General stays raw.
   - Slate: Coldfoot SNOTEL 958. Fitted on WY2006-15, the bias at Coldfoot in WY2016-26 goes from -0.44 to +0.10 C (wet hours -1.11 to +0.02), hourly RMSE 6.24 to 6.15. Trial 477, nothing refitted: discharge score 0.433 to 0.407, SWE 0.633 to 0.624, June-August soil bias at 5/20 cm 3.1/0.65 to 2.45/0.25 C, winter soil 0.1-0.2 C better.
   - `slate_added` and `slate_added_valley` now read `station_corrected`. `slate_added_stream` and `slate_added_stream_valley` were rebuilt on it on 24 Dec (build_cases takes the snowfall shape from the raw `remap.csv`, 2ef7134) and spun up again.
   - Salcha gets wet days too, from Fairbanks airport (60 km): Eielson is nearer but its reports skip precipitation (8% wet days in 2014). ERA5 rains on 81-85% of June and July days, Fairbanks on about 40%.
   - **Salcha's air is corrected (24 Dec evening).** NRCS still did not answer, so SNOTEL 951 and 952 come as daily means from NOAA GHCN-Daily (USS0045P03S Teuchet Creek, USS0044Q07S Upper Chena; the same values as NRCS's daily). `acquire_station_weather.py ghcnd` fetches them and `correct_forcing_to_station.py` gives them the forcing's own daily cycle; hourly files win where a station has them. `salcha_added_valley` reads `station_corrected`.
     Daily against hourly at Slate (`scratch/2026-12-24/daily_station`): monthly offsets within 0.12 C with Coldfoot alone, 0.26 C with Bettles for the lapse; wet hours 0.04-0.7 C too cold.
     Salcha, basin mean: -1.4 to -3.3 C a year, below 500 m -5 C in December and January, above 850 m -0.2 to -0.6 C in those months. Eielson airport, not used in the fit: December to February raw +4.2 to +5.1 C, corrected +0.1 to +0.4 C; June to September corrected -0.9 to -1.5 C, about 0.6 of it the HRU's 92 m of extra height. One water year runs; no search.
   - Tested 24 Dec on seven current glacier-basin picks, both formulas on one build and the same inputs (`scratch/2026-12-24/johansen`: run.sh, score.txt, ground.txt). Wolverine, Gulkana and Lemon: flow NSE unchanged to 0.01, volume within 0.01, balance RMSE within 2 mm, Lemon stream temperature RMSE within 0.01 C (September 0.04 C colder), bottom soil layer at most 0.11 C colder.
   - Slate added 477: discharge score 0.436 to 0.433. So existing picks stand for these four basins; only Salcha needs a new search because of it (its snow amount and soil have to be refitted anyway). Matanuska was not tested.
   - Slate added uses a fixed snow conductivity of 0.06 (smnv2000), not strm1997; the general setup scores SWEML by correlation, so it fits snow timing and not amount.
1. **Keep strm1997** (user, 24 Dec). It was chosen in round 14 on a measurement: Coldfoot SNOTEL 958's soil heat gives 0.055 W/m/K (0.03-0.09) at 177 kg/m3, and Jordan gives about twice Sturm. Snow at SNOTEL 951 has a similar density, 170-200 kg/m3 from November to March. jrdn1991 above only shows how sensitive the ground is; its colder ground would be right for the wrong reason.
   Looked for the excess heat elsewhere (checks 1-4 above): snow amount (171 mm against 113-154), the warm air, summer heat into the ground (organic mat, forest shade) and heat carried down by water.
2. Slope sunlight is on branch `slope-sun` (other session). Merge multi-calib into `dynamic-breakup` once it is there, rebuild, laptop and Anvil.
3. Copy `salcha_added_valley`, `cases.yaml` and `runs/calibrate.py` to Anvil only when other queued jobs cannot pick up the changes by accident; submit the jobs file.
4. The breakup ratios again over all springs.

## Running
- **Salcha discharge search: Anvil job 22906662** (`r16-salcha-valley`, `wide`, 1 node, 128 tasks, 10 h limit). Pending on priority at 17:09 EST 22 Dec, no start estimate.
  Round-16 settings: discharge NSE + SWEML SWE, 32 x 15, seeds 42 and 43, WY2006-15, then the evaluation. Expect 2-4 h of search once it starts.
  - Build `~/models/summa_breakup` = branch `dynamic-breakup` f3c4fac0. Job file `../2026-12-22/r16_salcha_valley.jobs`, copied up by `sync_salcha.sh`.
  - Output: `/anvil/scratch/x-avanb/summa_glacier_workflow/runs/salcha_general_valley/{r16,r16_s43}`; logs in `anvil/logs` there.
- The Slate valley searches (22888196, 22888197, 22888201) are estimated for 24 Dec about 14:00 EST. All other queued jobs belong to other work.

## Done
- ERA5 complete through Aug 2026 for both basins. NCAR lacks September's precipitation and radiation; the cases end July 2026, so it is not needed.
- Salcha cases `salcha_general_valley` and `salcha_general_stream_valley` built. Class "silt loam" added to `domain_soil_params.py`.
- Breakup test on default parameters (`../2026-12-22/breakup_test.py`, read with `breakup_read.py`). Day the ice leaves the gauge reach:

| year | observed | off | ratio 0 | 0.5 | 1 | 1.5 |
|---|---|---|---|---|---|---|
| 2005 | 29 Apr | 10 May | 24 Apr | 28 Apr | 25 Apr | 28 Apr |
| 2006 | 10 May | 26 Apr | 12 May | 6 May | 26 Apr | 26 Apr |

  Do not pick a ratio from this: winter flow is 0.1-1 m3/s against 6-8 observed, and in 2006 ratios 1 and 1.5 had no ice run.

## Branches, 23 Dec 08:30
| Branch | Commit | State |
|---|---|---|
| multi-calib | a690732f | `dynamic-breakup` merged on 24 Dec (user), breakup off by default (`streamBreakupRatio` -1); `summa/bin` rebuilt; not pushed |
| dynamic-breakup | a690732f | multi-calib bc480014 merged in. Before the header-only commit, with breakup off, bit-identical to multi-calib on gulkana_wolverine. Merged into multi-calib, same commit |
| develop | 0e6f480b | has the two upland-height commits; `streamSnowWidth` left out, it is stream code |

- Tests on dynamic-breakup: bundled stream temperature, gulkana_wolverine calibration (8 trials), Salcha at ratio 0.5 to June 2005. On develop: bundled mizuRoute, gulkana_wolverine. All pass.
- The merge conflicted on two new parameters added in the same place: `streamIceJamConc` is 227 and `streamSnowWidth` 228 in `iLookPARAM`.
- The laptop's `summa_breakup/bin` and Anvil's `~/models/summa_breakup` are still f3c4fac0. Rebuild the laptop's before the next breakup run; leave Anvil's alone until job 22906662 has finished.

## Land aspect now counts at Salcha, Matanuska and Slate (92c0abd7)
- The start file's own upland aspect is now kept. Before, land took the HRU attributes' aspect, which none of our files has, so its sunlight was that of flat ground.
- Salcha, Matanuska and Slate start files hold land aspects, so their land now gets sunlight by slope and aspect. Wolverine, Gulkana and Lemon hold none and stay flat.
- Salcha, default parameters, WY2005: peak basin snow 66.2 -> 66.9 mm, 20 May 2.9 -> 4.5 mm. Single reaches differ by up to 6 K on some days. Putting the old aspect back removes the difference.
- The Salcha search on Anvil runs the older build, flat land. Rerun its picks on the new build before using them for breakup; the same goes for Slate's valley searches.
- **User, 23 Dec: use slope and aspect in every basin. On hold, because SUMMA does not scale sunlight by slope.** `clrsky_rad` returns the slope's sunlight factor `hri` and `derivforce.f90` never uses it. Aspect only changes the zenith cosine, and `vegSWavRad.f90` drops all sunlight, diffuse too, in steps where that cosine is 0.
  So "sunlight by slope and aspect" above means only a loss on every slope and no gain on south slopes. Ice domains hold an aspect in every glacier basin, so they already have this.
  `aspect/sun.py`, results in `aspect/sun.txt`, gives WY2016 sunlight against flat ground, as now and with the direct beam scaled by `hri` (an estimate, not a SUMMA run).
- **Every aspect in the start files is the uphill bearing, 180 degrees off** (`dem_slope_aspect` in `glacier_zonal_stats.py`; `aspect/direction.py`). SUMMA's yearly ice update had its own error, a mirrored bearing. The directions in `aspect/sun.txt` are therefore reversed; do not use it.
- Trial, asked for by the user: SUMMA branch `slope-sun` (19ddb12a, worktree `summa_slope`, built, not merged). Direct sun follows the domain's slope and aspect, and `DOMnet_slope` is the slope of the mean gradient; the mean steepness overstates the effect (`aspect/slope_choice.txt`, whose bearings are also uphill).
- `aspect/patch_inputs.py` makes corrected start files in `aspect/inputs`; `aspect/run.sh` reran seven current picks as label `slope`. Compare with `height2`: `aspect/score_*.txt`, `snow_*.txt`, `change.txt`. Discharge and snow dates barely move; mass balance and glacier area move a little.
- **Adopted, 24 Dec (user).** `slope-sun` is merged into multi-calib (entry -112, `summa/bin` rebuilt) and ported to develop (7a166cec). An aspect of 0 or missing is flat ground to the sun: every water domain and many old files hold 0. Without an aspect, results are bit-identical on all 12 cases of summa_test_cases, both solvers, both branches.
- `glacier_zonal_stats.py`, `glacier_cold_state.py` and the stream and wetland builders now write downslope aspects and `DOMnet_slope`; `start_aspect.py` corrected every start file in runs/, tests/ and data/ (**Salcha's and Matanuska's included**; the untracked originals are in `aspect/before/`). Not spun up again.
- **Use the corrected files only with a build that has entry -112.** Older builds (`summa_breakup`, `summa_r14`, ...) read the aspects the old way; merge multi-calib into `dynamic-breakup` first. Do not sync them to Anvil until the queued old-build jobs finish.
- No round has been rerun; the seven picks barely move (above). Nothing is to be calibrated for this until the user says so.

## Also, 23 Dec
- Job 22906662 is still pending; Slurm's estimate moves (25 Dec 20:51, later 22 Dec 23:04, Anvil time).
- The CDS pressure-level jobs for Salcha and Matanuska are stopped; Lemon's and Slate's CDS jobs still run.
- The Matanuska glacier cutoff may change: table of cutoffs and how to change it are in the plan doc, Basin setup.

## Watch out
- **Widths changed 24 Dec** in `salcha_general_stream_valley` (77 to 71 m at the gauge) and `matanuska_general_stream_valley` (74 to 65 m), the USGS fit at mean flow; the inputs before are in `scratch/2026-12-24/usgs_widths/before`. Breakup runs before this used the wider reaches. `salcha_added_valley` now searches rain and upland snow over 0.8-1.25, as every added-data setup.
- **Do not run spinup.py on Salcha.** 30 cycles warm the ground at 3 m to 4-9 C; the permafrost map has about -3 to 0. The search starts from the mapped cold state.
  The cause is not found, and the long runs may thaw the permafrost too.
- **Matanuska's glacier-size cutoff is the user's, in another session.** It is committed (839c47e, 41 glaciers of at least 1 km2) and both cases build and run WY2005.
- Salcha's width exponent stays 0.12 (4af4958). It affects the stream case only.
- `runs/salcha_*`, `runs/matanuska_*` and their `data/domain_*` are not committed; do not clean them up.

## Next
1. `ssh anv squeue -j 22906662`. When done, copy `r16` and `r16_s43` back beside the case.
2. Check winter flow against 6-8 m3/s, and ground temperature at 3 m over the run. If either is off, fix that before breakup.
3. Rebuild `summa_breakup`, settle the land aspect question, then put the picked parameters in `salcha_general_stream_valley` and rerun `breakup_test.py` over all years, against the 22 observed breakup dates:
   `SUMMA_DIR=../summa_breakup scratch/2026-12-22/breakup_test.py salcha_general_stream_valley START END off 0 0.5 1 1.5`
4. Compare the Slate valley searches with round 16's bands. They use older builds, so the comparison with Salcha is not exact.
5. Merging `dynamic-breakup` into multi-calib: not yet (user, 23 Dec); ask again after the Salcha breakup results.

## Matanuska spun up, 24 December evening (`scratch/2026-12-24/matanuska_spinup/`)

- `matanuska_general_valley` and `matanuska_general_stream_valley`: 30 cycles of WY2005 on a690732f, then a clean WY2005 from the new state. Settled: the last cycle moves soil by at most 0.17 C and ice by 0.14 C (`check.py`; it needs the deleted `spinup/cycle_1.nc`, so rerun `run.sh` first). `coldState_cold.nc` is the state before. The spun-up files were 588 MB and are compressed to 5.6 MB, bit-identical.
- Permafrost thaws, as at Salcha and Slate: of the 10 upland HRUs over 50 % permafrost on ESA CCI, only HRU 8 (2139 m) stays frozen; the others end at 2.2 to 4.9 C at the bottom of the soil against -2.0 to 0.1 C at 2 m on the map. In the stream case the deepest bedrock is still near -0.1 to -0.3 C under thawed soil.
- HRU 8's accumulation zone holds 7.0 m w.e. after one year: 2.07 m of precipitation x 1.68 (precipElevGrad to 2478 m) x 2.05 (the general glacier snowfall rule). Not calibrated.
- Flow not compared with the gauge yet.

### Matanuska on the permafrost rule, and the snow test

- Both cases start from the rule in `soil_permafrost.py` (47f68ef): 10 land HRUs from the map (4, 8, 12, 16, 19, 20, 23, 24, 27, 28), the rest spun up. `coldState_spunup.nc` is the full spin-up. The reaches' HRUs hold no land area, so the stream rule changes no result there.
- **Matanuska needs multi-calib 92d58eef or later** (develop 570a914e): before it, the yearly glacier update sorted the 600 x 795 grid by insertion, minutes per glacier. summa_r17 and Anvil do not have it.
- Snow test (`snow.sh`, `read_snow.py`, `snow.txt`), WY2005-09, uncalibrated, upland snowfall x1, x0.5, x0.25. All 10 stay frozen at 3.2 m in all three. At x1 nine warm to -0.0 to -0.3 C by WY2009 (HRU 8 cools to -1.6); at x0.5 they end at -0.2 to -1.6; at x0.25 most reach -2 to -5, colder than the map. Summer thaw at x1 0.8-2.0 m against the map's 0.9-2.5 m. Not tested above x1 or beyond five years.
- So too much snow is not shown to be the cause: April 2005 basin SWE is 864 mm against SWEML's 820, the upland's 404. Later years cannot be compared, since the glacier accumulation zones carry snow over (1884 against 773 by 2009).

## Round 17 searches on the valley layout, submitted 25 Dec 04:00 JST (user's OK 24 Dec night)
Scripts and job files in `scratch/2026-12-25/breakup17/`. Anvil copy `/anvil/scratch/x-avanb/gw_breakup` (its own; `sync.sh CASE...` fills it), build `summa_r17f` (47f7aeea), queue `wide`.

| Job | Search (seeds 42 and 43, 32 x 15 trials) | Targets |
|---|---|---|
| 22940325 | `salcha_added_valley`, station-corrected air | discharge, SNOTEL snow (KGE) |
| 22940326 | `salcha_general_valley`, raw forcing | discharge, SWEML snow (correlation; `SWE_METRIC=corr`) |
| 22940336 to 22940339 | `matanuska_general_valley`, a chain | discharge, WGMS mass balance |

- Runs go to `calibration_r17` and `calibration_r17_s43`, each evaluated in the same job. `f_impede` stays 2, as in every 17; only the 17t searches vary it.
- Matanuska is slow: 17-42 min for four years, against 4-5 min at Salcha, so the 12 h limit of `wide` does not hold a search. `calibrate.py calibrate --resume` continues a stopped search from its last whole generation (its trials file kept as `<name>_part<k>.nc`), and each job of the chain waits for the one before. If the fourth ends early, submit another. The resume passed its test (22940335): it kept generation 1 as it was and ran generation 2.
- Start states: Salcha general has areas 22 and 25-28 spun up and the other 23 from the permafrost map; Salcha added starts all 28 from the map.
- **Check the snow amount of a pick before trusting it.** SWEML's correlation barely changes between trials, so the balanced pick can trade snowfall away. At Matanuska check that the ten mapped permafrost HRUs stay frozen.
- Afterwards: refit the breakup ratio on the Salcha pick.
