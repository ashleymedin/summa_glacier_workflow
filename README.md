# summa_glacier_workflow

The glacier setup and runs of SUMMA on Wolverine and Gulkana glaciers, Alaska: from global glacier
products and on-site observations to the domains, the tests and the full 2008–2022 calibrations of the
glacier paper. It sits beside the `summa` checkout and uses its executables; set `SUMMA_DIR` if summa is
elsewhere.

## Layout

| Path | What |
| --- | --- |
| `data/domain_{Gulkana,Wolverine}/` | each domain: the SYMFLUENCE upland domain, gridded ERA5 (`forcing/raw_data`, 2008–2022 from SYMFLUENCE, the rest from `acquire_era5.py`), the USGS station records, stakes and observations, copied in; and everything the pipeline writes |
| `data/domain_*/observations/` | `calibration` (the NetCDF targets `runs/calibrate.py` reads), `stations` (USGS weather stations, for the forcing correction), `storage/{mass_balance,grace,velocity}`, `streamflow`, `stream_temperature`, `lake_area`, `imagery`, `firn` and `campaigns` |
| `data/external/` | RGI 6.0, Herreid and Pellicciotti debris extent, Rounce debris thickness, Millan ice thickness, the USGS survey DEMs and outlines (`GlacierDEM`) and Hugonnet dh/dt (the domain YAMLs' `data:` paths); not in git |
| `domains/{wolverine,gulkana}.yaml` | each basin's added-data setup: bounding box, gauge, data paths, the USGS surveys, stations and stakes |
| `domains/lemon_creek.yaml`, `upland_domain.py` | Lemon Creek, the first basin built without SYMFLUENCE: its `upland:` block has `upland_domain.py` make the surface DEM (Copernicus GLO-30 on a 3 arc-second grid), MODIS land and SoilGrids soil classes, and the upland `attributes.nc`, `coldState.nc` and `trialParams.nc`, with SUMMA settings copied from a template domain |
| `run_study.py` | the whole study of a basin, both setups: `./run_study.py gulkana`, with `--steps observations domain cases calibrate evaluate checks` and `--setups general added`; calls the scripts below |
| `domains/{wolverine,gulkana}_general.yaml`, `seed_domain.py` | the general setup of each basin: global data only, in its own `data/domain_<Name>_general`, seeded from the added-data domain |
| `acquire_observations.py` | fetches the domain YAML's `observations:` block over `forcing_period` |
| `plot_proglacial.py`, `nhd_reach.py` | the terminus-and-gauge imagery figure, and the NHD stream length from the late-imagery terminus (the YAML's `terminus`) to the gauge, which the model's `stream: length` should match |
| `plot_basin_setup.py` | the setup figure: contours, glacier outlines, advance room, basin, HRUs and gauge for each basin and setup; `--grids`, `--stations`, `--streams`, `--reaches` add layers; panels are lettered a, b (Wolverine) and c, d (Gulkana) |
| `setup_glacier_domain.py` | runs the glacier pipeline on a domain, `--steps` to pick some |
| `cases.yaml`, `build_cases.py` | builds the tests and runs from the domains |
| `tests/` | short calibrations of each glacier (`test_calibration_{wolverine,gulkana}.sh`) |
| `runs/` | the four full runs and `calibrate.py`, which calibrates them and evaluates their fronts |

The pipeline's scripts: `glacier_rasters.py`, `glacier_extend.py`, `glacier_zonal_stats.py`,
`acquire_era5.py`, `remap_forcing.py`, `correct_forcing_to_station.py`, `spechum_ratio_from_campaign.py` and `glacier_cold_state.py`; and
`acquire_glacier_mass_balance.py` for the mass-balance observations; `acquire_arcticdem.py` fetches the ArcticDEM
strips the rasters step reads (into `data/external/GlacierDEM/`, not in git), before the rasters step. `acquire_balance_profile.py` writes the USGS
yearly balance profiles as a `glacierMassBalFile`, which `runs/rerun_trials.py --massbal` gives the flow model in
place of the simulated balance (USGS heights are ellipsoidal, 16.1 m above the model's at Gulkana, 14.0 at Wolverine).

`check_glacier_imagery.py` checks a domain's starting glacier and debris extent against the late-summer
Landsat or Sentinel-2 scene with the least cloud and snow, writing areas, classes and a figure per date to
`observations/imagery`.

`acquire_station_weather.py` writes hourly weather from a NOAA ISD station (an airport) or a USGS NWIS weather station in the
station-folder layout `correct_forcing_to_station.py` reads; its `--correct` picks the variables to correct, so Lemon Creek
corrects only precipitation, to Juneau Airport and the stakes. Its `snotel` source writes a SNOTEL's hourly air temperature.
`wet_day_correction.py` gives the forcing a station's share of wet
days, keeping ERA5's monthly totals, into a folder of `forcing/SUMMA_input` that a case names as its `forcing:` (Slate Creek:
`wet_days_bettles`, Bettles airport's 0.01 in gauge).

The observation scripts `acquire_streamflow.py`, `acquire_stream_temperature.py` and `acquire_grace_tws.py`
(and `scratch/unused_tools/acquire_groundwater_level.py`, for a well target) fetch records from the web and write them with `observation_netcdf.py`, in the
form a SUMMA calibration target reads. `add_stream_hru.py` gives a one-GRU domain a stream HRU and a one-reach
mizuRoute topology; `add_stream_network.py` splits tributary GRUs off it, each with its own reach, from a JSON
spec such as `wolverine_network.json`, Wolverine Creek's tributary network. `add_wetland.py` gives an HRU a
wetland domain (a proglacial lake or wetted forefield) copied from the stream domain's column, in the HRU's first
empty domain slot; a case's `stream:` and `wetland:` keys in `cases.yaml` run both from `build_cases.py`, and
`acquire_lake_area.py` measures open water in a box on every Sentinel-2 or Landsat scene, beside the gauged flow, to size it, and `acquire_velocity.py` puts ITS_LIVE annual speeds on the flow grid. `acquire_observations.py` runs all of them from the YAML.

`acquire_permafrost.py` cuts ESA CCI Permafrost v5 (ground temperature at 0–10 m, active layer thickness, permafrost
fraction; annual, 1 km) out over a domain into `attributes/permafrost`, and `acquire_soil_organic.py` SoilGrids 2.0 organic
carbon into `attributes/soil_organic`; both print the values per upland HRU, the evidence for a case's `ice_rich:` and
`organic:` keys. The maps also decide how a case's upland soil starts, HRU by HRU (`permafrost:` key, `soil_permafrost.py`): from
the map where it has permafrost, from the spin-up elsewhere. Glacier ice and debris are always spun up, and `spinup.py` puts the
mapped soil back at its end. An HRU that ESA CCI covers less than half of takes the values of the nearest covered HRU below it, and a stream HRU those of the lowest land HRU of its GRU.

## Building

```bash
./setup_glacier_domain.py domains/gulkana.yaml       # rasters extend hrus zonal era5 forcing coldstate
./setup_glacier_domain.py domains/gulkana_general.yaml # seed rasters extend hrus zonal coldstate (the forcing is linked)
./run_study.py gulkana                               # all of it, both setups: observations domain cases calibrate evaluate checks
./setup_glacier_domain.py domains/wolverine.yaml
./setup_glacier_domain.py domains/lemon_creek.yaml   # nhd surface rasters extend bands upland hrus zonal era5 forcing coldstate, no SYMFLUENCE
./build_cases.py cases.yaml                          # every test and run, or name some
```

1. **rasters.** RGI 6.0 outlines, replaced by the Herreid and Pellicciotti (2020) outline where it has
   one, and the benchmark glacier's by its last USGS survey outline before 2008 (`usgs_outline`: Gulkana
   11 August 2007, Wolverine 8 August 2006). Their ablation zones (buffered 50 m) and debris cover give the
   domain type: 1 upland, 2 accumulation, 3 clean ablation, 4 debris ablation. Their debris map is of one image
   (Gulkana 2010.7, Wolverine 2013.6): on the benchmark glacier, start-outline cells beyond their outline take the
   nearest type and thickness, and the debris area is scaled to the start by the ratio of the survey outlines' area
   (linear in time) at the start and in the image year, moving the debris edge over the ablation zone in whole cells.
   Debris thickness is Rounce
   et al. (2021), raised to 4 cm where thinner. The bed is Millan et al.'s (2022) reference surface less his
   thickness: the survey DEM `millan_reference` names, inside his 2010–2020 decade, else the start surface.
   His thickness is sampled once, bilinear, onto each grid, and outline cells he leaves bare take the nearest
   value. The flow model reads the bed and surface built on its own UTM grid (`*_elv_utm.tif`), not regridded
   from the DEM grid, which would move the margins' thin values inward. The reference survey is levelled to the
   DEM by `usgs_datum` (the DEM's offset from the surveys varies by tens of metres with slope), and where its
   outline has no ice the bed is its surface. The glacier surface is the DEM, or the benchmark glacier's start
   surface: one survey DEM (`dem`), or several (`dems`) interpolated linearly in time to `usgs_outline`'s date
   between the nearest surveys before and after it that cover each cell, or one survey carried to the date by a
   dh/dt mosaic (`dhdt`, a glob: Gulkana's 2007 survey by Hugonnet et al.'s 2000–2020 rate, as its 1993 and 2005
   surveys scatter 5 m on stable ground). Every survey is levelled to the
   reference by a plane and an elevation term fitted on ground under 20°. The start outline is that survey's,
   or between the two `outlines` listed, as the zero contour of their blended signed distances, its area
   linear in time. Where the surveys cover less than half a cell, the change from the DEM is carried
   harmonically to zero at the ice-free ground.
   Where `later_outline` names a later survey, the bed under the ice lost between the two outlines is the surface
   of the ArcticDEM strips after it (`acquire_arcticdem.py`, each levelled to the DEM on the ground), and that change
   of the bed is carried harmonically over the glacier within 250 m (`reach`), to zero at the ice-free ground. Millan
   is about three times too thick on Gulkana's debris-covered tongue; 250 m leaves the bed under Gulkana's 2024
   radar, which matches Millan, unchanged.
   The other glaciers of the basin have no survey outline, so `small_meltout` finds their melted-out cells from a series of
   strips instead (`acquire_arcticdem.py --series`: August and September, 2011 on, over the domain's bounding box, levelled
   to the DEM on the ground): a cell has melted out where the median of the strips since 2019 lies within 5 m of the bed
   and its height has changed by under 0.3 m yr⁻¹ since 2014, and the bed there is that median, carried over the glacier
   within 250 m. It lists the glaciers the model holds (`glaciers`); on Gulkana's four it finds 3 melted-out cells on the 50 m flow grid and none on the DEM grid.
2. **extend.** The basin is delineated on the bed above the gauge, and each glacier at least 80% inside
   it gets room to advance by dragging its terminus downstream.
3. **hrus.** Each HRU's area, centre, elevation, slope and contour length in `attributes.nc` and the HRU
   shapefile, from its polygon (in `utm_crs`) and the DEM.
4. **zonal.** Per-HRU debris thickness, domain-type cell counts, and elevation, slope and aspect of each
   domain type; and the HRU of every DEM cell.
5. **era5.** `acquire_era5.py` fetches each month of `forcing_period` not yet in `forcing/raw_data` from the CDS:
   temperature, humidity and wind at model level 137 and the surface pressure, shortwave, longwave and
   precipitation rates, the fields of the 2008–2022 record. `remap_forcing.py` takes every month to the HRUs
   by overlap area and lapses air temperature at 6.5 K km⁻¹ from the cells' elevation to the HRU's
   (`forcing/SUMMA_input`); it reproduces SYMFLUENCE's Gulkana forcing to float precision. The general domains scale the wind by month to CHELSA with one basin-wide ratio (`wind_climatology_basin`).
6. **forcing.** Two setups, one rule for every basin:
   - **general**: global data only, the forcing of step 5 as it is;
   - **added**: the same forcing corrected to the basin's own stations, into `forcing/SUMMA_input/station_corrected`, which the
     case names as `forcing: station_corrected`. The domain YAML names the stations (`observations: station_weather:`) and the
     variables to correct (`correct:`, default all). A basin without a weather station takes its nearest SNOTELs, which give air
     temperature only: two set the monthly lapse rate, one (`temp_station:`) keeps the forcing's own. The forcing's
     relative humidity is then kept. `wet_days:` first gives the forcing an airport's share of wet days.

   | Basin | Stations | Corrected |
   | --- | --- | --- |
   | Wolverine | USGS glacier stations | all, snowfall to the stakes |
   | Gulkana | USGS glacier stations | all, snowfall to the stakes |
   | Lemon Creek | Juneau Airport, USGS glacier station | all, rain to the airport and the 1280 m gauge, snowfall to the stakes |
   | Slate Creek | SNOTEL 958, Bettles airport | air temperature, wet days |
   | Salcha | SNOTEL 951 and 952, Fairbanks airport | air temperature, wet days |

   The correction:
   - air temperature by an offset per HRU, month and wet or dry hour;
   - humidity by a ratio on the same split;
   - shortwave and pressure by one ratio per HRU;
   - wind by the monthly station ratio;
   - precipitation (`gauge_rain`) by the undercatch-corrected gauges' monthly ratio to the forcing: at
     Gulkana the 1480 and 1725 m gauges interpolated in elevation, about 1.15 in June and 1.5–3 in
     July–September, where ERA5 has half the gauged rain; at Wolverine the single 990 m gauge on every HRU,
     0.36–0.69, where ERA5 has about twice the gauged precipitation; at Lemon Creek
     (`gauge_rain: rain`) the airport's ratio on rain alone, 0.49–0.73, rising by 0.00066 per m (`rain_grad`) to the 1280 m gauge's
     summer 2026 catch, about 1.2 there in summer; Wolverine and Gulkana have no rise above the highest gauge;
   - snowfall on the glacier domains (`glacier_snow_factor`) by the stakes' winter balances over that
     gauge-scaled snowfall, written to `corrections.csv` as `frozenPrecipMultip_glacier` (1 on an HRU
     without stakes), which `build_cases.py` puts in the case's `trialParams.nc`, with the stakes'
     `precipElevGrad` in `localParamInfo.txt`. The snowfall counts from the stake's fall visit, or with
     `stake_summer_end` (Gulkana, Lemon Creek) from the USGS date of the glacier-wide minimum, as the seasonal balance target does.

   Gulkana's April–August humidity comes from Wilson et al.'s 2024 Site B station. The output is `forcing/SUMMA_input/station_corrected`.
7. **coldstate.** `attributes_glac.nc` and `coldstate_glac.nc`:
   - **Ice:** five layers, 0.15 to 23 m, starting at the YAML's `ice_temp` (−1 °C for both glaciers), with ice fraction 0.90 to 0.98 down the column.
   - **Debris:** 2 to 5 soil layers over the ice, enough for the thickest debris cell in the HRU. The top
     layer is at most 5 cm and each layer below is a fixed ratio times the one above, as SUMMA re-splits
     the debris at each glacier update.
   - **Soil and debris temperature:** 1.5 °C above the HRU's mean air temperature over its first 12
     forcing months.

`build_cases.py` gives each case the domain's attributes and a cold state started from the case's own
first month, the year the calibration spins up over:

| Case | Where | Forcing | Scored |
| --- | --- | --- | --- |
| `wolverine_test` | `tests/wolverine` | raw, 2016–2019, stream HRU | 2017–2019, discharge + temperature + mass balance |
| `gulkana_test` | `tests/gulkana` | raw, 2008–2012 | 2009–2012, discharge + mass balance |
| `gulkana_wolverine` | summa `utils/test/test_calibration/gulkana_wolverine` | raw, Oct 2008 – Dec 2011, 2 GRUs | Oct 2009 – Dec 2011, each glacier's mass balance |
| `{wolverine,gulkana}_general` | `runs/` | raw ERA5, general domain, Oct 2004 – Sep 2026 | calibrated WY2006–2015 and evaluated WY2016–2026 on discharge and the WGMS annual mass change (`wgms_amce`) |
| `{wolverine,gulkana}_added` | `runs/` | station-corrected ERA5, added-data domain, Oct 2004 – Sep 2026 | calibrated WY2006–2015 and evaluated WY2016–2026 on discharge and the seasonal mass balance (Wolverine's water temperature in the evaluation) |
| `{wolverine,gulkana}_stream` | `runs/` | station-corrected ERA5, added-data domain with a stream HRU, a reach and a wetland domain in the terminus HRU (Wolverine's lake and delta, Gulkana's braided fan), hyporheic exchange and bedrock layers on, Oct 2015 – Sep 2026 | the stream-temperature runs: calibrated WY2017–2021 and evaluated WY2022–2026 on discharge, the seasonal mass balance and Wolverine's water temperature (`--search stream`) |

On raw ERA5 (the tests and the general runs) the glacier snowfall takes the stakes' elevation gradient, which no global
dataset gives: `build_cases.py` sets `precipElevGrad` to 0.0017 m⁻¹ (`GLACIER_SNOW_GRAD`) and writes the glacier domains'
`frozenPrecipMultip` in `trialParams.nc` as exp(0.0017 (z_HRU − z̄)) over the HRU's CHELSA precipitation ratio, z̄ the
glacier-area-weighted mean HRU elevation of the GRU. `calibrate.py` searches `frozenPrecipMultip@glacier` as a spatial
multiplier of that shape, so it is the glacier snowfall over ERA5's at z̄. The gradient is the stakes' winter balance
over ERA5's snowfall at Wolverine (0.0018) and Gulkana (0.0016), and the stakes alone give 0.0018–0.0020 there and at
Lemon Creek (`scratch/2026-11-17/twin2/snow_ratio_form.py`, `bw_gradient.py`).

**Keep the test cases on the general setup.** Every change to the general forcing or parameters (the `*_general.yaml`
domains, `remap_forcing.py`, the Site B factors against that forcing, the fixed values in `tests/*/summa_inputs`) must be
carried to all the glacier test cases:
- rebuild `wolverine_test`, `gulkana_test`, `gulkana_wolverine` and `gulkana_wolverine_testcases` (`build_cases.py`), and set any
  fixed value in their `localParamInfo.txt`, which an existing case does not re-copy from its template;
- `gulkana_wolverine` is summa multi-calib's `utils/test/test_calibration/gulkana_wolverine`; develop's copy has no stream HRUs
  (`scratch/2026-11-17/develop_testcase/strip_stream.py <multi-calib folder> <develop folder>`);
- spin each one up after a rebuild (`runs/spinup.py <case>`, which cycles a test case's first forcing year 30 times): the built
  cold state puts each soil layer at the first-year air temperature + 1.5 °C, a frozen 4 m column on cold uplands. Then carry
  `gulkana_wolverine`'s spun-up `coldState.nc` to develop's copy;
- `gulkana_wolverine_testcases` goes to summa_test_cases: `attributes.nc`, `coldState.nc`, `trialParams.nc` and
  `localParamInfo.txt` to `test_cases/settings/multiGruTestCases/gulkana_wolverine`, the forcing to
  `test_cases/input_data/gulkana_wolverine`, then `tools/convert_to_float.py gulkana_wolverine` there.

The stream cases take every parameter of their non-stream case (`parent:` in `cases.yaml`), so they are rebuilt after any
change to it.

## The full runs

```bash
cd runs
./spinup.py gulkana_added
./calibrate.py calibrate gulkana_added --search domain --population 32 --generations 15 --ranks 4
./calibrate.py evaluate  gulkana_added --ranks 2
```

The calibration scores the targets of the case in `cases.yaml` over its calibration water years, after `spinup.py` has
spun the case up over its first year. `--search paper1` (the default) searches the paper-1 calibrations' 29 parameters, one soil for
every domain and debrisConc pinned at 1 kg m-3. `--search domain` searches 32: the upland soil and the debris
apart (`name@upland`, `name@glacDbr`), their sand fractions setting the conductivity of the solids, and debrisConc;
it needs a SUMMA that reads bounds from `[calibration.parameters]` entries and the debris values that `domain_soil_params.py` writes
into trialParams.nc. `--search stream` adds the wetland's `wetlandStorageK` and `wetlandMinDepth` to the domain search
and scores the water temperature in the calibration, on a case with a wetland domain and a reach. Wall erosion is fixed at 1 mm yr-1. The evaluation reruns each front member
to the end of the evaluation years with its parameters pinned and scores those years, adding Wolverine's water
temperature, which the gauge records only from 2016. It writes `<name>_evaluation/evaluation.csv`. The observations
are in each domain's `observations/calibration`.

### Delete what is finished

The disk is nearly full. When a search, rerun or experiment is done with, delete its output folders (`runs/<case>/<name>`,
`_rerun`, `_evaluation`) and its scratch inputs, and remove temporary SUMMA checkouts and worktrees once their runs are kept.
Before deleting run output, check that no paper figure reads it: the `figs.sh` and `redraw.sh` scripts in `scratch/` hold the
figure commands, and the open `HANDOFF*.md` notes say what is still in use. Superseded rounds (an `_r9` beside a final, the
`cheap_*` searches once a full search replaces them) go as soon as the newer one is in the figures.

## Data

Downloaded by hand to the paths in the domain YAMLs:

| Product | Source |
| --- | --- |
| RGI 6.0 outlines, region 01 | https://daacdata.apps.nsidc.org/pub/DATASETS/nsidc0770_rgi_v6/ |
| Debris cover, ablation zones and outlines (Herreid and Pellicciotti, 2020), S1 | https://zenodo.org/records/3866466/files/SupplementaryInformation.zip |
| Debris thickness (Rounce et al., 2021) | https://n5eil01u.ecs.nsidc.org/HMA/HMA_DTE.001/2000.01.01/ |
| USGS benchmark-glacier survey outlines (McNeil et al., 2019, ver. 3.0), to `data/external/GlacierDEM/` | https://doi.org/10.5066/P9R8BP3K |
| Copernicus GLO-30 DEM tiles over the glaciers, to `data/external/Copernicus_GLO30/` | https://copernicus-dem-30m.s3.amazonaws.com/ (`Copernicus_DSM_COG_10_<tile>_DEM/<same>.tif`) |
| Elevation change rates 2000-2019 (Hugonnet et al., 2021), dhdt tiles of regions 01-02 | https://doi.org/10.6096/13 |
| Glacier thickness (Millan et al., 2022) | https://www.sedoo.fr/theia-publication-products/?uuid=55acbdd5-3982-4eac-89b2-46703557938c |
| USGS benchmark-glacier stations, stakes and glacier-wide balances | https://www.sciencebase.gov/catalog/item/6441de03d34ee8d4ade7d2a5 |
| USGS mass-balance stake positions (`Glacier_Mass_Balance_Sites.zip` of the same release), unzipped to `data/external/Glacier_Mass_Balance_Sites/`, for the stakes of `plot_basin_setup.py --stations` | https://www.sciencebase.gov/catalog/item/6441de03d34ee8d4ade7d2a5 |
| Gulkana 2024 Site B station (Wilson et al.) | `data/domain_Gulkana/observations/campaigns/wilson_2024` |
| Permafrost Characteristics of Alaska (Jorgenson et al., 2008), the shapefile unzipped flat into `data/external/Jorgenson2008_permafrost/`, for `acquire_permafrost.py` in Alaska (the site sends no intermediate certificate: verify with Let's Encrypt YR1 from http://yr1.i.lencr.org/ added to the CA bundle) | https://catalog.northslopescience.org/dataset/1725 |
| UAF Permafrost Laboratory Coldfoot borehole US29 (Romanovsky), yearly `.xls`, in `data/domain_SlateCreek/observations/permafrost_borehole/` | https://permafrost.gi.alaska.edu/site/cf1 |

The forcing, station records and built forcing are git-ignored (about 1 GB). Discharge and water
temperature come from `acquire_streamflow.py` and `acquire_stream_temperature.py`.

## Environment

```bash
conda env create -f environment.yml    # the glacier environment: every script here, pysheds and the imagery tools
conda activate glacier
```

The pysheds fork still calls `np.in1d`, so numpy stays below 2.4. `acquire_era5.py` needs a free CDS account,
the ERA5 licences accepted on the two dataset pages and the key in `~/.cdsapirc`. `spechum_ratio_from_campaign.py` pulls ERA5
with gcsfs and zarr, unless its cached pulls (`forcing/spechum_ratios_*_era5_*.npz`) are present.

## Other regions

The setup uses global products except in three places, which are US-only or have a choice to make for a new basin.

**Watersheds, streams and lakes.** `acquire_nhd.py` reads the USGS Watershed Boundary Dataset (12-digit HUC) and the National
Hydrography Dataset, and `basin_within: huc12` in a domain YAML then clips the basin to the gauge's watershed and holds a glacier only if most of
its area is in it. Without `shapefiles/nhd.gpkg` the basin is the one delineated on the bed and a glacier needs `--gru-threshold` (0.8)
of its cells in it, which can keep a glacier across a divide the bed puts in the wrong place. For Canada, Chile and Iceland, to write
as `acquire_*` scripts that make a `huc12`, `flowlines` and `waterbodies` layer of the same names (not done yet; sources to check before use):

| Region | Watershed of the gauge | Streams | Lakes |
| --- | --- | --- | --- |
| global fallback | HydroBASINS (Lehner and Grill, 2013), the sub-basin level nearest HUC12 | HydroRIVERS | HydroLAKES (Messager et al., 2016) |
| Canada | Water Survey of Canada station basins, or the national and provincial hydrometric basin layers | National Hydrographic Network (NRCan) | National Hydrographic Network |
| Chile | Dirección General de Aguas basin and sub-basin layers | national hydrography layer of the DGA, if published | HydroLAKES |
| Iceland | to find: the national land survey or the Icelandic Met Office basin layers, else HydroBASINS | national hydrography, else HydroRIVERS | HydroLAKES |

Gauge discharge and water temperature are fetched by `acquire_streamflow.py` (WSC, USGS; a DGA or Icelandic source needs a function in it).
The stakes, weather stations and survey outlines of the added-data setup are USGS Benchmark Glacier data; elsewhere the added-data
setup has to name its own, and a basin without them has the general setup only.

**Glaciers that join.** `glacier_extend.py` gives glaciers whose advance room meets advance room one flow grid. A glacier whose room
reaches another glacier's body, as the Root glacier's would the Kennicott's, is the case `--merge body` (YAML `merge_glaciers: body`)
joins as well. The default, `room`, leaves Wolverine and Gulkana as they are; `body` changes neither.
