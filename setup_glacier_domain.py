#!/usr/bin/env python3
"""Run the glacier setup of a domain in data/, step by step, from its domain YAML.

Steps, in order (--steps picks some; the default is all of them):

  seed      seed_domain.py: a domain with seed_from (the general setup) starts from its source's static files
  nhd       acquire_nhd.py: the USGS watershed (HUC12), flowlines and lakes around the domain, for basin_within and the plots
  surface   upland_domain.py surface (YAML with upland:): surface DEM, land and soil classes, SUMMA settings
  rasters   glacier_rasters.py: domain type, RGI id, debris thickness and bed rasters
  extend    glacier_extend.py: basin on the bed, glacier-capable cells downstream (needs pysheds)
  bands     make_hrus.py: the HRUs, elevation bands of the surface cut to the basin and the glaciers in it
  upland    upland_domain.py upland (YAML with upland:): upland attributes.nc, coldState.nc and trialParams.nc of the HRUs;
            Wolverine and Gulkana keep the ones SYMFLUENCE made
  hrus      hru_attributes.py: HRU area, centre, elevation, slope and contour length from the polygons and DEM
  vegetation upland_domain.py vegetation (YAML with landclass:): each HRU's vegetation class and forcing height
  zonal     glacier_zonal_stats.py: per-HRU debris, domain-type, elevation, slope and aspect statistics
            (start_aspect.py writes the aspects and net slopes into start files already built)
  era5      acquire_era5.py and acquire_era5_levels.py over the YAML's forcing_period (months not yet in
            forcing/raw_data and raw_levels), then remap_forcing.py: forcing/SUMMA_input
  forcing   wet_day_correction.py (YAML with wet_days:), spechum_ratio_from_campaign.py (if the YAML names a campaign) and
            correct_forcing_to_station.py (temp_station: names one station, as a SNOTEL, to take the temperature from alone):
            forcing/SUMMA_input/station_corrected
  coldstate glacier_cold_state.py: attributes_glac.nc and coldstate_glac.nc, started from cold_start

The tests and runs are then built from the domains by build_cases.py.

    ./setup_glacier_domain.py domains/wolverine.yaml --steps zonal coldstate
"""

import argparse
import os
import subprocess
import sys

from domain_config import load_config

HERE = os.path.dirname(os.path.abspath(__file__))
STEPS = ("seed", "nhd", "surface", "rasters", "extend", "bands", "upland", "hrus", "vegetation", "zonal", "era5", "forcing", "coldstate")
SEEDED = ("seed", "rasters", "extend", "bands", "hrus", "vegetation", "zonal", "era5", "coldstate")  # raw ERA5 is read from the source domain; no station correction


def run(*args):
    print("\n$ " + " ".join(str(x) for x in args), flush=True)
    subprocess.run([str(x) for x in args], check=True)


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    p.add_argument("config", help="domain YAML in domains/")
    p.add_argument("--steps", nargs="+", choices=STEPS)
    a = p.parse_args()
    c = load_config(a.config)
    a.steps = a.steps or list(SEEDED if c.get("seed_from") else [s for s in STEPS if s != "seed"])
    project = c["project_dir"]
    py = sys.executable

    if "seed" in a.steps:
        run(py, os.path.join(HERE, "seed_domain.py"), a.config)
    if "nhd" in a.steps and c.get("basin_within") and not c.get("seed_from"):
        run(py, os.path.join(HERE, "acquire_nhd.py"), a.config)
    if "surface" in a.steps and c.get("upland"):
        run(py, os.path.join(HERE, "upland_domain.py"), a.config, "surface")
    if "rasters" in a.steps:
        run(py, os.path.join(HERE, "glacier_rasters.py"), a.config)
    if "extend" in a.steps:
        run(py, os.path.join(HERE, "glacier_extend.py"), a.config)
    if "bands" in a.steps:
        run(py, os.path.join(HERE, "make_hrus.py"), a.config)
    if "upland" in a.steps and c.get("upland"):
        run(py, os.path.join(HERE, "upland_domain.py"), a.config, "upland")
    if "hrus" in a.steps:
        run(py, os.path.join(HERE, "hru_attributes.py"), a.config)
    if "vegetation" in a.steps and (c.get("landclass") or c.get("upland", {}).get("landclass")):
        run(py, os.path.join(HERE, "upland_domain.py"), a.config, "vegetation")
    if "zonal" in a.steps:
        run(py, os.path.join(HERE, "glacier_zonal_stats.py"), a.config)
    if "era5" in a.steps:
        if not c.get("seed_from") and not os.path.islink(os.path.join(project, "forcing", "raw_data")):  # linked raw data is another domain's
            for script, source in (("acquire_era5.py", ()), ("acquire_era5_levels.py", ()), ("acquire_era5_levels.py", ("--source", "cds"))):
                run(py, os.path.join(HERE, script), c["forcing_period"]["first"], c["forcing_period"]["last"], a.config, *source)
        run(py, os.path.join(HERE, "remap_forcing.py"), a.config)
    if "forcing" in a.steps:
        forcing = os.path.join(project, "forcing", "SUMMA_input")
        attributes = os.path.join(project, "settings", "SUMMA", "attributes.nc")
        source = forcing
        if c.get("wet_days"):  # a station's share of wet days first, the forcing's monthly totals kept
            w = c["wet_days"]
            source = os.path.join(forcing, "wet_days_" + w["station"].split(":")[1])
            run(py, os.path.join(HERE, "wet_day_correction.py"), forcing, os.path.join(project, c["stations"], w["station"]), source,
                "--fit-years", *w["fit_years"])
        args = [py, os.path.join(HERE, "correct_forcing_to_station.py"), source,
                os.path.join(project, c["stations"]), attributes, os.path.join(forcing, "station_corrected")]
        if c.get("temp_station"):
            args += ["--temp-station", str(c["temp_station"])]
        if c.get("stakes"):
            args += ["--stakes", os.path.join(project, c["stakes"])]
        if c.get("stake_summer_end"):
            args += ["--stake-summer-end", os.path.join(project, c["stake_summer_end"])]
        if c.get("gauge_shield"):
            args += ["--gauge-shield", c["gauge_shield"]]
        if c.get("gauge_rain"):
            args += ["--gauge-rain"] + (["--gauge-rain-only"] if c["gauge_rain"] == "rain" else [])  # rain: snowfall keeps the forcing's
        if c.get("glacier_snow_factor"):
            args += ["--glacier-snow-factor"]
        if c.get("rain_grad") is True:
            args += ["--rain-grad"]
        elif c.get("rain_grad"):  # a gradient of its own, m-1
            args += ["--rain-grad", str(c["rain_grad"])]
        if c.get("fit_years"):
            args += ["--fit-years", *c["fit_years"]]
        if c.get("correct"):
            args += ["--correct", *c["correct"]]
        if c.get("wind_10m"):
            args += ["--wind-10m", *c["wind_10m"]]
        if c.get("wind_station"):
            args += ["--wind-station", str(c["wind_station"])]
        if c.get("stake_gru"):
            args += ["--stake-gru", str(c["stake_gru"])]
        if c.get("precip_grad"):
            args += ["--precip-grad"]
            state = os.path.join(project, "settings", "SUMMA", "coldstate_glac.nc")  # the coldstate step's, from a previous setup
            if os.path.exists(state):
                args += ["--glacier-state", state]
        campaign = c.get("spechum_campaign")
        if campaign:
            ratios = os.path.join(project, campaign["ratios"])
            run(py, os.path.join(HERE, "spechum_ratio_from_campaign.py"), forcing, attributes,
                os.path.join(project, campaign["station"]), campaign["latitude"], campaign["longitude"],
                campaign["elevation"], ratios)
            args += ["--spechum-ratios", ratios]
        run(*args)
    if "coldstate" in a.steps:
        run(py, os.path.join(HERE, "glacier_cold_state.py"), project, "--domain", c["domain"], "--utm-epsg", c["utm_epsg"],
            "--start", c.get("cold_start", "2008-01"), "--soil-offset", c.get("soil_offset", 1.5),
            "--ice-temp", c.get("ice_temp", -5.0))


if __name__ == "__main__":
    main()
