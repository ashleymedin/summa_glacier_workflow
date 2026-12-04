# Round 12 for glacier.tex: what it needs before launch (4 Dec 2026)

Round 12 recalibrates the four paper-1 cases (`wolverine_general`, `gulkana_general`, `wolverine_added_10b`, `gulkana_added_10b`)
on current multi-calib, the same way as round 11 (`scratch/2026-12-03/r11/run.sh`). The launcher is `run.sh` here.
Ready to launch (4 Dec): the knob is chosen, the cases are set and summa_r12 is built.

## 1. Upland precipitation: `upland_precip: total` (the user's choice, 4 Dec)

From the pair test against round 11's seed 42 (`scratch/2026-12-03/HANDOFF_precip_multiplier.md`):

| Case | round 11 best Q, cal / eval | `_pm` best Q, cal / eval |
|---|---|---|
| wolverine_general | 0.871 / 0.840 | 0.913 / 0.866 |
| wolverine_added_10b | 0.876 / 0.837 | 0.893 / 0.863 |
| gulkana_general | 0.924 / 0.670 | 0.925 / 0.717 |
| gulkana_added_10b | (its `_pm` search was still running) | |

Done:
- `precip-multiplier` merged into multi-calib (a9ed1253).
  - `streamShadeFrac` and `precipMultip` are the last two `iLookPARAM` members; the constructor runs to 225.
  - Changelog entry 105 (86766a64).
  - Bit-identical to multi-calib at the default on gulkana_wolverine: all 20 float outputs.
- The four cases have `upland_precip: total` in cases.yaml and the `precipMultip` line in localParamInfo.txt (workflow 2754449).
  - No rebuild: those were the only differences from the `<case>_pm` copies the pair test ran (an unused `gwTempWindow` line
    aside, which SUMMA ignores; Gulkana general's per-HRU `glacierTempReduction` in `_pm` equals the basin value).
- Not switched: `lemon_general_grus` (lemon_grus_snow already has it). Stream cases inherit the key from their parent at their next
  rebuild.

## 2. summa_r12

`~/Research/SummaSundials/summa_r12`: detached at multi-calib 86766a64, built in `build/cmake_build_mizu` as summa_r11 was (Release,
MPI, mizuRoute, SUNDIALS). `bin/` has `summa_sundials_mizuroute.exe` (spin-up) and `summa_sundials_mizuroute_opt.exe`
(calibration).

## 3. Launch

```bash
~/Research/SummaSundials/summa_glacier_workflow/scratch/2026-12-04/r12/run.sh > runs/logs/r12.log 2>&1 &
```

- It spins up each case again (30 cycles of WY2005), then runs seeds 42 and 43 at 32 × 15 with 4 ranks, two searches at a time,
  and evaluates each.
- It writes `calibration_r12` and `calibration_r12_s43`; rounds 10 and 11 stay.
- Round 11 took about 18 h on 8 cores. Start it when the cores are free: on 4 Dec gulkana_added_10b_pm was still calibrating,
  with Lemon's r11 evaluations and three stream reruns.
- It starts `caffeinate` itself and sets `OMPI_MCA_mpi_yield_when_idle=1`.

## What changed since round 11 (multi-calib 01ed6791 → now)

Only these reach the paper cases (no streams; `groundwatr bigBuckt`; `deepTherml none`):

| Entry | Change | Effect on the paper cases |
|---|---|---|
| −104 | Frozen area counts only root-zone ice that caps the surface | Seasonal frost in spring thaw. In gulkana_wolverine: Wolverine unchanged; Gulkana uplands −44 mm surface runoff per 15 months; routed −0.4% |
| −101 | Runoff over soil thawed above frozen ground leaves at the lowest thawed layer's temperature, heat exchanged | Small soil-heat change in spring thaw; no stream temperature here |
| −100 | Faster van Genuchten and conductivity powers | Last-digit differences |
| 105 | precipMultip: one multiplier on the upland's rain and snow, searched as `precipMultip@upland` | The upland precipitation (replaces the upland snowfall multiplier in the search) |

The rest are stream or MODFLOW only (stream shade, reach depth, reach ice, stream_temp gating, GWE), or don't apply: −99 and
−103 act on `bbLatflow` lateral flow, and 102 on per-layer trial parameters.

Apart from the precipMultip line, the four cases' inputs are unchanged since round 11 (workflow ecab47f, 6f6b53c).

## After it finishes

- Compare with round 11 on `evaluation.csv` and pick the paper trials as before. Update tab:calibrationParameters and its `\atlim`
  marks, the results figures and tables, and the end-of-run glacier figures.
- glacier.tex for precipMultip: the text is already in (4 Dec); only the values wait for round 12.
  - $\mu_\text{precip}^\text{upland}$, the upland's rain and snow under one multiplier, is described in the general-setup forcing
    paragraph, the added-data paragraph and the forcing table.
  - Its tab:calibrationParameters row has `\tbd` in all four value columns.
  - The two results sentences say "calibrated to `\tbd`", with the too-wet (Wolverine) and too-dry (Gulkana) direction kept. Comments
    under them give the pair test's fronts: Wolverine general 0.21–0.41, Wolverine added 2.07–2.22, Gulkana general 2.63–3.59.
- glacier_forcing_runs.tex has a `\TODO` at the end (sec:streamtemp): comment on the permafrost state in every basin, starting from
  Gulkana's warm ground.
- **Ground temperature: commented out in glacier.tex** (end of `sec:param-details`). The user keeps the paragraph as a LaTeX comment:
  a possible point for glacier.tex's discussion if it matters, or for the stream-temperature papers (`coldstream.tex`,
  `glacier_forcing_runs.tex`), where ground and groundwater temperature feed the water.
  - What it says (round 11): every spin-up runs at the default parameters and leaves no upland soil frozen through the summer
    (1 Oct 2005 states; only Gulkana's debris base keeps ice). In the calibrated runs, Gulkana's upland snow (about ×2.5) keeps
    HRU 1's ground surface at +1 to +4 °C, against ESA CCI Permafrost v5's −1.5 °C and permafrost under 84% of the HRU.
  - If it is used: recheck on round 12 (precipMultip changes the upland snow) and cite the ESA CCI dataset itself (only `obu2019`,
    its method, is in references.bib).

## Test cases (done 4 Dec, separately)

All glacier test cases now start from a spun-up state (`runs/spinup.py <case>`; a case with no calibrate dates cycles its first
forcing year), not the frozen 4 m column of the built cold state:
- workflow `tests/gulkana_wolverine_testcases`, `tests/gulkana`, `tests/wolverine`;
- summa_test_cases `gulkana_wolverine` (558ca0c);
- summa multi-calib and develop `utils/test/test_calibration/gulkana_wolverine`.

## After round 12: the rest of the rebuild (carried over from `scratch/2026-12-03/HANDOFF_rebuild.md`)

Every SUMMA branch is merged; reach break-up work is still open and goes in when it lands.
- **Stream cases**, after their parent's round-12 trial is chosen: rebuild `wolverine_stream_delta`, `wolverine_general_stream`,
  `gulkana_stream`, `gulkana_general_stream` and `lemon_stream_grus`, spin up, rerun the pinned trial and the stream stages.
  - Add `stream_shade: maps` to them first: only the Slate cases have it in cases.yaml.
  - Manning n is settled (Jarrett fitted at the gauge, `gauge: usgs:<site>`), as are the `permafrost:` keys.
- **Slate**: round 12 on summa_r12 (frozen-cap −104, runoff mat −101, reach depth, friction fix all in). glacier_forcing_runs.tex's
  rise paragraph (sec:streamtemp, "Why the water warms too early") lists the causes and says the combined result waits on this trial;
  then make the Slate figure (`plot_slate_runs.py`) and state the result there. Ask the user which Slate variants to delete first.
- **Lemon**: `lemon_general_grus` and `lemon_grus_snow`, rebuild, spin up, search; `reachOutletElev` still open
  (`HANDOFF_lemon_friction.md` step 3).
- **build_inputs still doesn't refresh**: a rebuild copies the template only when `summa_inputs` is missing, so 13 cases keep a dead
  `gwTempWindow` line (SUMMA ignores it). Fix before the stream rebuilds (`rebuild/audit.py`).
- **Delete** `summa_r11`, `summa_lemon`, `summa_fric_lk`, `summa_rain` once nothing runs from them.
