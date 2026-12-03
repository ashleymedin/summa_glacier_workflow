# Upland precipitation multiplier: test against round 11 before deciding (3 Dec 2026)

For the session running round 11 (`scratch/2026-12-03/r11/run.sh`). **Don't stop round 11.** Nothing here changes it: the new
search is behind a case key that no round 11 case has.

## What changed

- **SUMMA branch `precip-multiplier`** (worktree `summa_lemon`, built in `build/cmake_build_mizu`). It holds multi-calib 01ed6791
  (merge 4f3e03bc) plus `precipMultip` (df1e5ac9, changelog entry 101 in 0bcd9def):
  - rainfall = pptrate × fracrain × precipMultip;
  - snowfall = pptrate × (1 − fracrain) × precipMultip × frozenPrecipMultip.

  Default 1, bounds 0.2–5. It replaces the branch's old `liquidPrecipMultip`. Not merged into multi-calib.
- **Bit-identical at the default.** gulkana_wolverine (summa_test_cases, IDA, double precision) on `summa_lemon/bin` against
  `summa_r11/bin`: all 23 output variables equal over 10,968 steps. With precipMultip 1.5, routed runoff rises ×1.15 and SWE ×1.73.
- **Workflow 6c8f0b4.** A case with `upland_precip: total` in cases.yaml:
  - calibrate.py searches `precipMultip@upland` in place of `frozenPrecipMultip@upland`, with the same 0.2–5 bounds;
  - build_cases.py writes the `precipMultip` line into localParamInfo.txt;
  - the wetland and reach domains take the upland's value on any forcing;
  - stream cases inherit the key.

  The parameter count is unchanged. Only `lemon_grus_snow` has the key so far. **Older binaries (summa_r11 included) reject a
  `precipMultip` line**, so a case with the key needs `SUMMA_DIR=…/summa_lemon` (or multi-calib once it is merged).

## Why

- glacier.tex already says Wolverine's general upland snowfall multiplier sits at its lower bound (0.21) because ERA5 × CHELSA is
  too wet there, and Gulkana's near its upper bound (4.78) because it is too dry. A snowfall-only knob cannot remove or add rain.
- Basin closure on raw ERA5 (`scratch/2026-12-03/lemon_forcing/closure.py`; P needed = runoff − ice loss + ~0.2 m ET):
  Wolverine ~0.8, Gulkana ~2.0, Lemon ~1.7, Slate ~1.0.
- The paper trials already apply about the closure total; they get it as snow. That is Lemon's wrong annual shape (HRU2 never melts
  out) and its discharge-against-WGMS conflict.
- This is not the change rejected on 26 Nov (`scratch/2026-11-26/DECISIONS_precip_rise.md`). That was the elevation rise of rain and
  upland snow above the gauges in the added-data forcing. A multiplier on all upland precipitation has not been tried.

## The test: a like-for-like pair with round 11's seed 42

Round 11's seed-42 searches are finished on all four cases (`calibration_r11`). Since the new binary reproduces round 11 at the
default, a second seed-42 32 × 15 search that swaps only the knob is a pair whose difference is the knob alone.

1. Add four shadow cases to cases.yaml: copies of `wolverine_general`, `gulkana_general`, `wolverine_added_10b` and
   `gulkana_added_10b` named `<case>_pm`, with `dest: runs/<case>_pm` and `upland_precip: total`. Build them
   (`build_cases.py cases.yaml <case>_pm`); the forcing is read in place, so they are small. Check that each localParamInfo.txt has
   the precipMultip line, and that `hyporhTdyn` is not `proxy` (a rebuild keeps the old decision file).
2. With `SUMMA_DIR=$HOME/Research/SummaSundials/summa_lemon` and `OMPI_MCA_mpi_yield_when_idle=1`: spin up, then run
   `calibrate.py calibrate <case>_pm --search domain --population 32 --generations 15 --ranks 4 --seed 42 --name calibration_r11`,
   then evaluate, as r11/run.sh does.
   - Run them after round 11's seed-43 searches, or two at a time when 8 cores are free. Generals first: they are where the
     multiplier sat on its bounds.
   - Start `caffeinate -ims`.
3. Compare each pair (`runs/<case>/calibration_r11` against `runs/<case>_pm/calibration_r11`):
   - fronts in calibration and held out: discharge KGE, WGMS (general) or stakes (added-data);
   - the upland multiplier against its bounds;
   - the applied precipitation and its snow share (`scratch/2026-12-03/lemon_forcing/applied.py`, rerun of the balanced trial);
   - the end-of-run glacier against the imagery.
   - the upland melt-out against MODIS: Gulkana HRU 1 fSCA for WY2006–2012 in `scratch/2026-12-03/gulkana_warm/hru1_modis_sca.nc`
     (`modis_hru1.sh`). Round 11's trials melt HRU 1's upland out on 24 June – 23 July under 1.3–2.7 m of SWE (440: snow
     ×2.55; 465 general: 2.2 m/yr). That keeps the ground at +1 to +4 °C against ESA CCI's −0.7 to −2 °C, so it is
     also the test for Gulkana's permafrost start (`HANDOFF_permafrost_mat.md`, item 0).
     - **First look (3 Dec), WY2006–2012:** MODIS keeps a summer floor of about 0.2 (the HRU's ice). Its half-cover date is
       1 June – 12 July, and it reaches the floor about when the model melts out: within a week in 2007, 2008 and 2011. 2009
       is 4 weeks late. So the melt-out date alone barely separates the trials. The pair test must compare the fSCA curve's
       decline through June, and peak SWE (insulation), not only the last snow day.

## Decision (the user's)

- **If the pair is level or better:** adopt it.
  - Add `upland_precip: total` to the four paper cases, plus `lemon_general_grus` and the stream cases' parents.
  - Merge `precip-multiplier` into multi-calib.
  - Rerun round 11 as round 12 on that build (the user accepts a round 12 for glacier.tex, 3 Dec).
  - Repin and rerun the Gulkana stream cases (440, 465) and recheck HRU 1's GST against ESA CCI.
  - In glacier.tex, rewrite the μ_snow^upland row of tab:calibrationParameters, the forcing table and the two sentences on the
    upland multiplier at its bounds.
- **If it is worse at Wolverine and Gulkana:** keep round 11 as it is.
  - Lemon then stands alone on its key, with a reason in glacier_forcing_runs.tex.
- Either way:
  - the closure factor becomes a reported diagnostic, not a switch (the user dropped the ±15% idea);
  - `lemon_general_grus` is queued behind round 11 on summa_r11 with the old knob (`scratch/2026-12-03/lemon_general/run.sh`).
    If the four cases switch, it should switch too.

Commit locally only; never push; no Co-Authored-By.
