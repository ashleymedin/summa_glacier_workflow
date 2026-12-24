#!/usr/bin/env python3
"""Build the SUMMA cases (tests and full runs) of cases.yaml from the glacier domains in data/.

Each case takes its domain's attributes_glac.nc and a cold state written for its own first forcing month
(glacier_cold_state.py --start), so the soil starts from the air temperature of the year the run spins up
over. Its text settings and trialParams.nc are the case's own, kept in <dest>/summa_inputs. Its forcing is
the domain's raw ERA5 (forcing/SUMMA_input), the station correction (forcing/SUMMA_input/station_corrected) or another
folder there named by `forcing:` (e.g. wet_days_bettles, wet_day_correction.py, which keeps ERA5's amounts, so is treated as raw)
over the case's months: copied into <dest>/forcing for a test, read in place for a run. The soil parameters
that differ between the upland soil and the debris are then written into its trialParams.nc (domain_soil_params.py).

  stream   the domain gets a stream HRU and a one-reach topology (add_stream_hru.py), or with `stream: grus` a stream HRU
           and reach per GRU of a split domain (add_stream_grus.py), whose forcing
           and topology are written into <dest>, with the mizuRoute parameters of `routing`
           (default tests/wolverine/mizuroute.param), their wscale set to the reach width;
           `outlet_elevation` (m, the domain DEM's at the gauge) makes the reach's friction heat that of the fall
           from the glacier front to it rather than its slope times its length; `grow: true` writes the reach path
           into the glacier grids (reach_dist.py), so the reach grows as the glacier leaves it (SUMMA reach-length), from `grow_from`
           (m up the path from the gauge, the fan below it) when given; with `stream: grus`, a
           case-level `grow: true` does so for each GRU's reach
  wetland  a stream case gets a wetland domain (add_wetland.py) of the given area (m2) and elevation (m) in one
           land HRU, the lowest unless `hru` gives its hruId; `depth` (m) and `temp` (K) start its water.
           `outlet_depth` is wetlandMinDepth, its mean depth filled to the outlet (m): [value, lower, upper] to search
           it, one value to fix it. `max_area` (m2) lets its area follow its volume up to that, `shape` is wetlandShape
           (stage as area to that power below the outlet), `mask` (an index of the domain's observations.lake_area
           boxes) writes the cells it fills once free of ice (wetland_mask.py), or `basin: bed` takes the lake the glacier bed
           holds below its sill (bed_lake.py: max_area, elevation, outlet_depth, shape and the mask, unless given), `sed_conc` is wetlandSedConc, the
           sediment its inflow carries (m3 of deposit per m3), and `settle_vel` is wetlandSettleVel, how fast it settles (m s-1);
           `flat_area` is wetlandFlatArea, the area it gains per metre above its outlet (m2 m-1), `floor` for the valley
           floor's along the reach (valley_floor.py); `storage_k` is wetlandStorageK (s, default forefield.STORAGE_K). A list of wetlands, each with its `hru`, puts them in order: one with
           `feeds_next: 1` drains to the next open one of its GRU (SUMMA wetlands in series), `use_mask: 0` keeps a lake
           already open at its area, and `gru`/`under_ice` pass bed_lake.py --gru/--under-ice; each takes its own parameter
           values by domain in trialParams.nc; which water is a lake, delta or fan follows proglacial_water.py's rule
           (seen water is a lake, a dry ice-free bed basin is not, one under ice is a candidate only): check a case with --check
  delta    a second wetland in the lake's HRU, the braided delta above it (area, elevation, and the wetland keys above plus
           flat_area, storage_k and fetch): it takes the glacier runoff and drains to the lake once the lake is open; the two
           take their own parameter values by domain in trialParams.nc
  proglacial  true: each wetland (a list in order down the path) takes its lake from the domain's proglacial.json
           (proglacial_water.py): the footprint's area as max_area, Huggel's depth as outlet_depth, its Copernicus surface as
           elevation and SUMMA's paraboloid as shape; a lake under the start ice opens on its footprint cells (wetlandMask), an open one starts full; keys given
           in cases.yaml win
  forefield  true: the reach and its fan or delta from the domain's forefield.json (forefield.py): for a fan the reach the path above
           the plain, growing from its head, and the wetland the plain at its low-flow area and elevation; for a delta the `delta`
           keys get its low-flow area and elevation; no wetland where it finds none
  width_exp  a stream case's at-a-station width exponent b (streamWidthExp): the wetted width is the reach's times
           min(1, (Q/Q_ref)^b), Q_ref `ref_runoff` (streamRefRunoff, m s-1, the gauge's mean runoff) times the upstream area;
           fixed, written to basinParamInfo.txt; b is fitted at the gauge (scratch/2026-12-02/width_exp/fit_b.py)
  ref_runoff  also sets each reach's Manning n (man_n in topology.nc, reach_roughness.py): Jarrett (1984) at the reach's mean-flow
           depth, its coefficient fitted to the open-water channel measurements of the domain's streamflow gauge, or of
           `gauge` (usgs:<site>, for a general domain, which names none); without measurements Jarrett's 0.39
  merge    two domains become one, one GRU each, with their HRUs, glacier grids and forcing side by side; a part with a
           stream may have a `wetland` and a `delta`, whose parameters are set by domain in trialParams.nc
  decisions  choices of modelDecisions.txt that differ from the template's
  canopy_height  {MODIS class: [top, bottom]} (m) in TBL_MPTABLE.TBL's MODIS block, e.g. a tundra that snow buries
  organic        organic mat thickness (m) on the upland soil, its parameters by layer in trialParams.nc (organic_layer.py);
                 organic_set {name: value} replaces its peat values
  ice_rich       the upland soil starts with this fraction of its porosity in water, frozen where the cold state is (soil_ice_rich.py)
  permafrost     cci or jorgenson: the upland soil starts from the domain's permafrost maps (soil_permafrost.py on
                 attributes/permafrost/hru_permafrost.csv of acquire_permafrost.py): temperatures from ESA CCI, and ice-saturated
                 below the active layer where the named map puts permafrost; permafrost_frac its water fraction of porosity (0.9)
  tundra_snow_k  conductivity of the snow on the tundra HRUs (W m-1 K-1; fixedThermalCond_snow, with thCondSnow smnv2000), in
           trialParams.nc; the others keep local_params' value
  stream_shade  maps: each stream HRU's streamShadeFrac, the share of its sky its valley walls and bank vegetation hide, from
           the domain's attributes/stream_shade.json (stream_shade.py), by its GRU; fixed, written into trialParams.nc
  parent   the non-stream case a stream case is built on: every parameter line of its localParamInfo.txt and
           basinParamInfo.txt replaces the stream case's, which keeps only its own stream, wetland and reach lines

    ./build_cases.py cases.yaml gulkana_test wolverine_test
"""

import argparse
import csv
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

import netCDF4 as nc4
import numpy as np
import yaml

from domain_config import load_config
from shaw_cooling import shaw_k
from reach_roughness import set_reach_roughness
from forefield import STORAGE_K, apply

HERE = os.path.dirname(os.path.abspath(__file__))


def months_between(first, last):
    y0, m0 = map(int, first.split("-"))
    y1, m1 = map(int, last.split("-"))
    return [f"{y:04d}{m:02d}" for y in range(y0, y1 + 1) for m in range(1, 13) if (y0, m0) <= (y, m) <= (y1, m1)]


def forcing_files(forcing_dir, months):
    """The domain's monthly forcing files for the months, in order."""
    files = []
    for m in months:
        found = glob.glob(os.path.join(forcing_dir, f"*{m}.nc"))
        if len(found) != 1:
            raise SystemExit(f"expected one forcing file for {m} in {forcing_dir}, found {len(found)}")
        files.append(found[0])
    return files


def write_file_list(path, names):
    with open(path, "w") as f:
        f.writelines(f"{n}\n" for n in names)


def domain_cold_state(config, start, out_dir):
    """attributes_glac.nc and coldstate_glac.nc of a domain, the cold state started at start, in out_dir."""
    c = load_config(os.path.join(HERE, "domains", f"{config}.yaml"))
    subprocess.run([sys.executable, os.path.join(HERE, "glacier_cold_state.py"), c["project_dir"],
                    "--domain", c["domain"], "--utm-epsg", str(c["utm_epsg"]), "--start", start, "--soil-offset", str(c.get("soil_offset", 1.5)),
                    "--ice-temp", str(c.get("ice_temp", -5.0)), "--output-dir", out_dir], check=True)
    return c


def forcing_dir_of(c, forcing):
    base = os.path.join(c["project_dir"], "forcing", "SUMMA_input")
    return base if forcing == "raw" else os.path.join(base, forcing)


def csv_row(path, key):
    """The values after key in the first column of a corrections.csv or remap.csv, or None."""
    if os.path.exists(path):
        for row in csv.reader(open(path)):
            if row and row[0] == key:
                return [float(x) for x in row[1:]]
    return None


# keys of cases.yaml a stream case takes from its parent when it lacks them
INHERITED = ("upland_soil", "air_cooling", "firn_viscosity", "upland_snow_grad", "upland_precip")


def inherit_params(inputs, parent):
    """Every parameter line of the parent case's localParamInfo.txt and basinParamInfo.txt in place of the case's own;
    the case's lines the parent lacks (stream, wetland, reach) stay."""
    key = lambda l: l.split("|")[0].strip() if "|" in l and not l.lstrip().startswith("!") else None  # noqa: E731
    for name in ("localParamInfo.txt", "basinParamInfo.txt"):
        theirs = {key(l): l for l in open(os.path.join(parent, name)) if key(l)}
        path = os.path.join(inputs, name)
        mine = open(path).readlines()
        have = {key(l) for l in mine if key(l)}
        out = [theirs.get(key(l), l) if key(l) else l for l in mine]
        out += [l for k, l in theirs.items() if k not in have]
        if out and not out[-1].endswith("\n"):
            out[-1] += "\n"
        open(path, "w").writelines(out)


def set_param_line(params, name, value, lower, upper):
    lines = [l for l in open(params) if l.split("|")[0].strip() != name]
    if lines and not lines[-1].endswith("\n"):
        lines[-1] += "\n"
    num = lambda x, d: f"{x:12.{d}f}" if x == 0 or 1e-3 <= abs(x) < 1e6 else f"{x:12.4e}"  # noqa: E731  SUMMA's reader takes no 20-digit fields
    lines.append(f"{name:<26}| {num(value, 6)} | {num(lower, 4)} | {num(upper, 4)}\n")
    open(params, "w").writelines(lines)


# winter-balance elevation gradient of the snowfall (m-1): the median yearly slope of ln(bw) on stake elevation is 0.0018-0.0021
# on six USGS glaciers of 0.8-290 km2 (scratch/2026-11-19/snow_gradient/bw_gradient_all.py)
GLACIER_SNOW_GRAD = 0.002


def set_precip_grad(inputs, source, c, spec):
    """precipElevGrad and tempLapseRate in the case's localParamInfo.txt: the gradient from the station correction's
    corrections.csv (added), else GLACIER_SNOW_GRAD (general), the lapse rate the year's mean of the monthly ones the forcing was
    carried to the HRUs with (corrections.csv, else remap_forcing's remap.csv)."""
    path = os.path.join(source, "corrections.csv")
    params = os.path.join(inputs, "localParamInfo.txt")
    grad = csv_row(path, "precipElevGrad_per_m")
    set_param_line(params, "precipElevGrad", grad[0] if grad else GLACIER_SNOW_GRAD, 0.0, 0.005)
    lines = [l for l in open(params) if l.split("|")[0].strip() != "glacierSnowFactor"]
    open(params, "w").writelines(lines)
    lapse = csv_row(path, "lapse_rate_K_per_km") or csv_row(os.path.join(source, "remap.csv"), "lapse_rate_K_per_km")
    if lapse is None:
        raise SystemExit(f"no lapse_rate_K_per_km in {source}/corrections.csv or remap.csv; rerun remap_forcing.py")
    set_param_line(params, "tempLapseRate", -np.mean(lapse[:12]) / 1000.0, 0.0, 0.0098)
    set_glacier_factors(params, not os.path.exists(path), c, spec)


GLACIER_DOMAIN_TYPES = (2, 3, 4)  # glacCln1, glacCln2, glacDbr

# firn viscosity (Pa s) of Arthern et al. (2010)'s compaction law for a 1 mm grain radius, the largest of temperate firn:
# r^2 exp(E_c / R T_frz) / k_c, with k_c = 9.2e-9 and E_c = 60 kJ/mol
FIRN_VISCOSITY = 1.0e-3 ** 2 * np.exp(60.0e3 / (8.314 * 273.16)) / 9.2e-9


def part_cooling(inputs, parts):
    """glacierTempReduction by HRU in trialParams.nc of a merged domain, Shaw et al.'s k of each part's main_glacier."""
    k = []
    for c, folder in parts:
        with nc4.Dataset(os.path.join(folder, "attributes.nc")) as a:
            k += [shaw_k(c["main_glacier"])] * len(a.dimensions["hru"])
    with nc4.Dataset(os.path.join(inputs, "trialParams.nc"), "a") as t:
        var = t["glacierTempReduction"] if "glacierTempReduction" in t.variables else t.createVariable("glacierTempReduction", "f8", ("hru",))
        var[:] = np.array(k)
    print(f"{inputs}/trialParams.nc: glacierTempReduction by HRU", " ".join(f"{x:.3f}" for x in k))


def set_glacier_snowfall(inputs, source, snow_top=None, upland_snow_grad=False):
    """frozenPrecipMultip (dom, hru) in trialParams.nc: the stake ratio of each HRU on its glacier domains and 1 elsewhere,
    from the station correction's corrections.csv; without one (raw ERA5), the snowfall shape of glacier_snow_shape. With snow_top
    (m, the highest stake) a glacier domain above it gets the snowfall at that elevation, flat above; with upland_snow_grad the
    upland domains take the rise of rain above the gauges (rain_multiplier_above_gauges)."""
    factor = csv_row(os.path.join(source, "corrections.csv"), "frozenPrecipMultip_glacier")
    if factor is None:
        # a forcing corrected in temperature only keeps the snowfall of the raw forcing, whose remap.csv is one folder up
        ratio = csv_row(os.path.join(source, "remap.csv"), "precip_ratio") or csv_row(os.path.join(source, "..", "remap.csv"), "precip_ratio")
        glacier_snow_shape(inputs, [ratio])
        return
    with nc4.Dataset(os.path.join(inputs, "coldState.nc")) as c:
        types = np.asarray(c["domType"][:]).reshape(c["domType"].shape[-2:]).T  # (dom, hru), with or without scalarv
    n_hru = types.shape[1]
    if len(factor) < n_hru and not np.isin(types[:, len(factor):], GLACIER_DOMAIN_TYPES).any():
        factor = list(factor) + [1.0] * (n_hru - len(factor))  # HRUs appended after the land ones (a stream HRU) have no glacier
    with nc4.Dataset(os.path.join(inputs, "trialParams.nc"), "a") as t:
        if "dom" not in t.dimensions:
            t.createDimension("dom", types.shape[0])
        if len(factor) != len(t.dimensions["hru"]) or types.shape != (len(t.dimensions["dom"]), len(t.dimensions["hru"])):
            raise SystemExit(f"{source}/corrections.csv: {len(factor)} glacier snowfall ratios for {len(t.dimensions['hru'])} HRUs")
        if "glacierSnowFactor" in t.variables:
            raise SystemExit(f"{inputs}/trialParams.nc holds glacierSnowFactor, which SUMMA no longer has; rebuild it")
        var = t["frozenPrecipMultip"] if "frozenPrecipMultip" in t.variables else t.createVariable("frozenPrecipMultip", "f8", ("dom", "hru"))
        value = np.where(np.isin(types, GLACIER_DOMAIN_TYPES), np.array(factor)[None, :], 1.0)
        if snow_top:
            grad = csv_row(os.path.join(source, "corrections.csv"), "precipElevGrad_per_m")[0]
            with nc4.Dataset(os.path.join(inputs, "coldState.nc")) as c, nc4.Dataset(os.path.join(inputs, "attributes.nc")) as at:
                z = np.ma.filled(c["DOMelev"][:], 0).reshape(types.shape[::-1]).T
                z0 = np.asarray(at["elevation"][:], float)[None, :]
            high = np.isin(types, GLACIER_DOMAIN_TYPES) & (z > snow_top)
            value = np.where(high, value * (1.0 + grad * (snow_top - z0)) / np.maximum(1.0 + grad * (z - z0), 0.1), value)
        if upland_snow_grad:
            rise = csv_row(os.path.join(source, "corrections.csv"), "rain_multiplier_above_gauges")
            value[types == 1] = np.broadcast_to(np.array(list(rise) + [1.0] * (n_hru - len(rise))), value.shape)[types == 1]
        var[:] = value
    print(f"{inputs}/trialParams.nc: glacier frozenPrecipMultip", " ".join(f"{x:.3f}" for x in factor))


def glacier_snow_shape(inputs, ratios):
    """frozenPrecipMultip (dom, hru) in trialParams.nc for raw ERA5: exp(GLACIER_SNOW_GRAD (z_hru - z_gru)) over the HRU's
    CHELSA precip_ratio on the glacier domains and 1 elsewhere, z_gru the glacier-area-weighted mean HRU elevation of the
    HRU's GRU, so the glacier snowfall follows the stake gradient over ERA5's and the calibration's spatial multiplier
    frozenPrecipMultip@glacier is its ratio to ERA5's snowfall at z_gru. ratios: remap.csv's precip_ratio of each merged
    part in HRU order, the HRUs appended after them (a stream HRU) taking 1."""
    with nc4.Dataset(os.path.join(inputs, "coldState.nc")) as c:
        shape = c["domType"].shape[-2:]
        types = np.asarray(c["domType"][:]).reshape(shape).T  # (dom, hru)
        area = np.ma.filled(np.asarray(c["DOMarea"][:]).reshape(shape).T, 0.0)
    with nc4.Dataset(os.path.join(inputs, "attributes.nc")) as a:
        z = np.asarray(a["elevation"][:], float)
        gru = np.asarray(a["hru2gruId"][:])
    ratio = np.concatenate([np.ones(0)] + [np.asarray(r, float) for r in ratios])
    ratio = np.concatenate([ratio, np.ones(len(z) - len(ratio))])
    glacier = np.isin(types, GLACIER_DOMAIN_TYPES)
    ice = np.where(glacier, np.maximum(area, 0.0), 0.0).sum(axis=0)  # glacier area of each HRU
    factor = np.ones(len(z))
    for g in np.unique(gru):
        m = gru == g
        if ice[m].sum() > 0:
            factor[m] = np.exp(GLACIER_SNOW_GRAD * (z[m] - np.sum(z[m] * ice[m]) / ice[m].sum())) / ratio[m]
    with nc4.Dataset(os.path.join(inputs, "trialParams.nc"), "a") as t:
        if "dom" not in t.dimensions:
            t.createDimension("dom", types.shape[0])
        var = t["frozenPrecipMultip"] if "frozenPrecipMultip" in t.variables else t.createVariable("frozenPrecipMultip", "f8", ("dom", "hru"))
        var[:] = np.where(glacier, factor[None, :], 1.0)
    print(f"{inputs}/trialParams.nc: glacier snowfall shape", " ".join(f"{x:.3f}" for x in factor))


def glacier_part_ratios(c, folder):
    """remap.csv's precip_ratio of a merged part's land HRUs, 1 for the stream HRU appended after them."""
    ratio = csv_row(os.path.join(forcing_dir_of(c, "raw"), "remap.csv"), "precip_ratio")
    with nc4.Dataset(os.path.join(folder, "attributes.nc")) as a:
        n = len(a.dimensions["hru"])
    return list(ratio) + [1.0] * (n - len(ratio))


# glacier wind and air temperature above freezing over the forcing's, from Gulkana Site B (Wilson et al. 2026),
# wind_exposure_from_campaign.py and air_cooling_from_campaign.py: against the stations for the station-corrected
# forcing, against the general setup's HRU 2 for raw ERA5
SITE_B_DIR = {False: os.path.join(HERE, "data", "domain_Gulkana", "forcing"),
              True: os.path.join(HERE, "data", "domain_Gulkana_general", "forcing")}


def wind_exposure_station(raw=False):
    """The campaign's heat-weighted ratio of glacier-surface wind to the forcing's (raw ERA5 or the stations)."""
    path = os.path.join(SITE_B_DIR[raw], "wind_exposure_wilson2024.csv")
    for row in csv.DictReader(open(path)):
        if row["month"] == "all":
            return float(row["heat_weighted_ratio"])
    raise SystemExit(f"no campaign ratio in {path}")


def air_cooling_station(raw=False):
    """The campaign's glacier-surface air temperature above freezing as a fraction of the forcing's (raw ERA5 or the stations)."""
    path = os.path.join(SITE_B_DIR[raw], "air_cooling_wilson2024.csv")
    for row in csv.DictReader(open(path)):
        if row["month"] == "all":
            return float(row["factor"])
    raise SystemExit(f"no campaign factor in {path}")


def set_glacier_factors(params, raw, c, spec):
    """glacierWindFactor (Site B's against the case's forcing), glacierTempReduction (Shaw et al.'s k of the domain's
    main_glacier, or Site B's where the case says air_cooling: site_b) and firnViscosity (the case's firn_viscosity, else
    FIRN_VISCOSITY) in localParamInfo.txt."""
    set_wind_factor(params, wind_exposure_station(raw))
    if spec.get("air_cooling") == "site_b" or c.get("main_glacier"):  # a basin without glaciers keeps the template's
        k = air_cooling_station(raw) if spec.get("air_cooling") == "site_b" else shaw_k(c["main_glacier"])
        set_param_line(params, "glacierTempReduction", k, 0.0, 1.0)
    set_param_line(params, "firnViscosity", spec.get("firn_viscosity", FIRN_VISCOSITY), 1.0e12, 1.0e14)


def set_wind_factor(params, value):
    """glacierWindFactor in localParamInfo.txt, the glacier surface wind over the forcing's: the campaign's, since it
    trades off with the snow albedo; windExposure, which it replaces, is dropped."""
    lines = [l for l in open(params) if l.split("|")[0].strip() != "windExposure"]
    open(params, "w").writelines(lines)
    set_param_line(params, "glacierWindFactor", value, 0.3, 1.5)


def merge_netcdf(paths, out, concat, shift, keep=None):
    """One file of several domains' files, concatenated along the dimensions in concat, the others padded to
    the largest, padding at each variable's fill value, compressed; shift(name, values, k) renumbers part k's
    ids. keep, if given, lists the variables written."""
    srcs = [nc4.Dataset(p) for p in paths]
    for s in srcs:
        s.set_auto_mask(False)
    with nc4.Dataset(out, "w", format="NETCDF4") as d:
        for name in srcs[0].dimensions:
            size = sum(len(s.dimensions[name]) for s in srcs) if name in concat else \
                max(len(s.dimensions[name]) for s in srcs if name in s.dimensions)
            d.createDimension(name, size)
        for name, v in srcs[0].variables.items():
            if keep is not None and name not in keep:
                continue
            fill = getattr(v, "_FillValue", None)
            grid = [len(d.dimensions[x]) for x in v.dimensions[:2]] + [1, 1] if v.dimensions[:2] == ("ygrid", "xgrid") else None
            var = d.createVariable(name, v.dtype, v.dimensions, fill_value=fill, zlib=v.dtype != str, complevel=4, chunksizes=grid)
            var.setncatts({k: v.getncattr(k) for k in v.ncattrs() if k != "_FillValue"})
            shape = tuple(len(d.dimensions[x]) for x in v.dimensions)
            if not shape:
                var.assignValue(v.getValue())
                continue
            axes = [v.dimensions.index(c) for c in concat if c in v.dimensions]
            if not axes:
                var[:] = v[:]
                continue
            axis = axes[0]
            data = np.full(shape, fill if fill is not None else 0, dtype=v.dtype)
            start = 0
            for k, s in enumerate(srcs):
                part = shift(name, np.array(s[name][:]), k)
                idx = [slice(0, n) for n in part.shape]
                idx[axis] = slice(start, start + part.shape[axis])
                data[tuple(idx)] = part
                start += part.shape[axis]
            var[:] = data
    for s in srcs:
        s.close()


def summa_shift(hru_offsets):
    """Renumbering of a SUMMA file's ids when domains are merged: HRUs by hru_offsets, GRUs and reaches by part."""
    def shift(name, part, k):
        if name == "hruId":
            return part + hru_offsets[k]
        if name in ("gruId", "hru2gruId"):
            return part + k
        if name == "cell2hruId":
            return np.where(part > 0, part + hru_offsets[k], part)
        if name == "streamSegId":
            return np.where(part > 0, part + k, part)
        return part
    return shift


def topology_shift(name, part, k):
    """Renumbering of a one-reach topology when domains are merged: the GRU, its reach and the reach below."""
    if name in ("hruId", "hruToSegId", "segId"):
        return part + k
    if name == "downSegId":
        return np.where(part > 0, part + k, part)
    return part


def write_trial_params(trial, attributes):
    """trialParams.nc of a merged domain: its HRU and GRU ids, and the per-GRU values the case's own
    trialParams.nc already holds (by GRU), the rest at their defaults."""
    keep = {}
    if os.path.exists(trial):
        with nc4.Dataset(trial) as t:
            keep = {v: np.array(t[v][:]) for v in t.variables if t[v].dimensions == ("gru",) and v != "gruId"}
    with nc4.Dataset(attributes) as a:
        hru_ids, gru_ids = np.array(a["hruId"][:]), np.array(a["gruId"][:])
    with nc4.Dataset(trial, "w", format="NETCDF4") as d:
        d.createDimension("hru", len(hru_ids))
        d.createDimension("gru", len(gru_ids))
        d.createVariable("hruId", "i4", ("hru",))[:] = hru_ids
        d.createVariable("gruId", "i4", ("gru",))[:] = gru_ids
        for name, values in keep.items():
            if len(values) != len(gru_ids):
                raise SystemExit(f"{trial}: {name} has {len(values)} GRUs, the domain {len(gru_ids)}")
            d.createVariable(name, "f8", ("gru",))[:] = values


def stream_domain(c, spec, stream, first, last, tmp, files, source):
    """The domain with a stream HRU and a one-reach topology, built by add_stream_hru.py in tmp/built."""
    settings = os.path.join(tmp, "settings")
    shutil.copytree(os.path.join(c["project_dir"], "settings", "SUMMA"), settings)
    shutil.copy(os.path.join(tmp, "attributes_glac.nc"), os.path.join(settings, "attributes_glac.nc"))
    shutil.copy(os.path.join(tmp, "coldstate_glac.nc"), os.path.join(settings, "coldstate_glac.nc"))
    write_file_list(os.path.join(settings, "forcingFileList.txt"), [os.path.basename(f) for f in files])
    built = os.path.join(tmp, "built")
    if stream == "grus":  # a reach per GRU of a split domain, as wide as mizuRoute makes it
        routing = open(os.path.join(HERE, spec.get("routing", "tests/wolverine/mizuroute.param"))).read()
        wscale = str(spec.get("wscale") or re.search(r"(?m)^\s*wscale\s*=\s*(\S+)", routing).group(1))
        subprocess.run([sys.executable, os.path.join(HERE, "add_stream_grus.py"), os.path.join(HERE, "domains", f"{spec['domain']}.yaml"),
                        settings, source, built, "--attributes", "attributes_glac.nc", "--cold-state", "coldstate_glac.nc",
                        "--first-month", first, "--last-month", last, "--wscale", wscale] + (["--grow"] if spec.get("grow") else []), check=True)
        return built
    if stream.get("grow"):  # a growing reach's HRU spans its whole path, from the fan's head (or the gauge) up the bed to the glacier's head
        from nhd_reach import stream_path
        stream = {**stream, "length": round(stream_path(c["project_dir"], c["utm_crs"]).length - float(stream.get("grow_from", 0.0)))}
        print(f"growing reach: {stream['length']} m of path above its outlet")
    subprocess.run([sys.executable, os.path.join(HERE, "add_stream_hru.py"),
                    settings, source, built, "--attributes", "attributes_glac.nc", "--cold-state", "coldstate_glac.nc",
                    "--first-month", first, "--last-month", last,
                    "--length", str(stream["length"]), "--slope", str(stream["slope"]), "--width", str(stream["width"]),
                    "--elevation", str(stream["elevation"]), "--latitude", str(stream["latitude"]),
                    "--longitude", str(stream["longitude"])], check=True)
    return built


def set_reach_width(routing, topology, width):
    """wscale in a one-reach case's mizuRoute parameters, so the reach is as wide as its stream HRU: mizuRoute's width
    is wscale x the square root of the area above the reach."""
    with nc4.Dataset(topology) as t:
        area = float(np.sum(t["area"][:]))
    text, n = re.subn(r"(?m)^(\s*wscale\s*=\s*)\S+", lambda m: f"{m.group(1)}{width / np.sqrt(area):.6g}", open(routing).read())
    if n != 1:
        raise SystemExit(f"{routing} has no wscale")
    open(routing, "w").write(text)


def wetland_domain(inputs, wetland, domain, param_lines=True):
    """A wetland domain in one land HRU of the cold state in inputs (add_wetland.py); returns that HRU's id.
    param_lines=False leaves localParamInfo.txt to the caller (a merged part has none)."""
    spec = wetland
    with nc4.Dataset(os.path.join(inputs, "attributes.nc")) as a:
        ids, elev = np.array(a["hruId"][:]), np.array(a["elevation"][:], float)
        land = np.array(a["streamSegId"][:]) <= 0
    if "hru" in wetland:
        found = np.where((ids == wetland["hru"]) & land)[0]
        if len(found) != 1:
            raise SystemExit(f"wetland: no land HRU {wetland['hru']} in {inputs}/attributes.nc")
        ix = int(found[0])
    else:
        ix = int(np.where(land, elev, np.inf).argmin())
    cold = os.path.join(inputs, "coldState.nc")
    yaml_path = os.path.join(HERE, "domains", f"{domain}.yaml")
    if wetland.get("basin") == "bed":  # the lake the glacier bed holds below its sill (bed_lake.py); keys given in cases.yaml win
        opts = ([f"--gru={wetland['gru']}"] if "gru" in wetland else []) + ["--under-ice"] * bool(wetland.get("under_ice"))
        out = subprocess.run([sys.executable, os.path.join(HERE, "bed_lake.py"), os.path.join(inputs, "attributes.nc"), yaml_path, "--json", *opts],
                             check=True, capture_output=True, text=True).stdout.strip().splitlines()[-1]
        found = json.loads(out)
        spec.update({k: v for k, v in found.items() if k not in spec})  # the caller's entry, for its parameters by domain
        wetland = {**found, **wetland}
        print(f"wetland from the bed: {out}")
    args = [f"--{k}={wetland[k]}" for k in ("depth", "temp") if k in wetland]
    max_area = float(wetland.get("max_area", 0))
    if max_area > 0:
        args.append(f"--contour={np.sqrt(max(max_area, wetland['area']))}")
    subprocess.run([sys.executable, os.path.join(HERE, "add_wetland.py"), cold, cold + ".wet", "--hru", str(ix),
                    "--area", str(wetland["area"]), "--elev", str(wetland["elevation"]), *args], check=True)
    os.replace(cold + ".wet", cold)
    if param_lines:
        wetland_param_lines(os.path.join(inputs, "localParamInfo.txt"), wetland)
    if wetland.get("basin") == "bed":
        subprocess.run([sys.executable, os.path.join(HERE, "bed_lake.py"), os.path.join(inputs, "attributes.nc"), yaml_path,
                        "--write", "--hru", str(int(ids[ix])), *opts], check=True)
    elif "footprint" in wetland:  # the lake's seen footprint (proglacial: true)
        fp = os.path.join(inputs, f"wetland_footprint_{int(ids[ix])}.json")
        with open(fp, "w") as f:
            json.dump(wetland["footprint"], f)
        subprocess.run([sys.executable, os.path.join(HERE, "wetland_mask.py"), os.path.join(inputs, "attributes.nc"),
                        os.path.join(HERE, "domains", f"{domain}.yaml"), str(max_area), str(int(ids[ix])), "--footprint", fp], check=True)
    elif "mask" in wetland:
        if max_area <= 0:
            raise SystemExit("wetland: a mask needs max_area")
        subprocess.run([sys.executable, os.path.join(HERE, "wetland_mask.py"), os.path.join(inputs, "attributes.nc"),
                        os.path.join(HERE, "domains", f"{domain}.yaml"), str(max_area), str(int(ids[ix])),
                        "--box", str(wetland["mask"])], check=True)
    return int(ids[ix])


def proglacial_lakes(spec):
    """A case spec with `proglacial: true` given its lakes from the domain's proglacial.json, upstream first, one per wetland."""
    if not spec.get("proglacial"):
        return spec
    c = load_config(os.path.join(HERE, "domains", f"{spec['domain']}.yaml"))
    with open(os.path.join(HERE, c["project_dir"], "observations", "proglacial", "proglacial.json")) as f:
        rule = json.load(f)
    lakes = sorted((lk for p in rule["paths"].values() for lk in p["lakes"]), key=lambda lk: -lk["from_gauge_m"])
    wets = spec.get("wetland", [])
    one = isinstance(wets, dict)
    wets = [wets] if one else wets
    if len(wets) != len(lakes):
        raise SystemExit(f"{spec['domain']}: proglacial.json has {len(lakes)} lake(s), the case {len(wets)} wetland(s)")
    out = []
    for w, lk in zip(wets, lakes):
        r = {"max_area": lk["area_m2"], "outlet_depth": lk["depth"], "elevation": lk["elevation"], "shape": 1.0}  # SUMMA's paraboloid
        if lk["under_start_ice"] >= 0.5:  # shut under the start ice: it opens on its footprint as the ice leaves
            r.update(area=0, footprint={"crs": rule["crs"], "wkt": lk["footprint"]})
        else:
            r.update(area=lk["area_m2"], depth=lk["depth"])
        out.append({**r, **w})
    return {**spec, "wetland": out[0] if one else out}


def wetland_param_lines(params, wetland):
    """A wetland's values as the parameter lines of a localParamInfo.txt (the defaults other domains take)."""
    max_area = float(wetland.get("max_area", 0))
    if "outlet_depth" in wetland:
        depth = wetland["outlet_depth"]
        set_param_line(params, "wetlandMinDepth", *(depth if isinstance(depth, list) else [depth, 0.01, 50.0]))
    if max_area > 0:
        set_param_line(params, "wetlandMaxArea", max_area, 0.0, 1e9)
    if "shape" in wetland:
        set_param_line(params, "wetlandShape", wetland["shape"], 0.1, 10.0)
    if "sed_conc" in wetland:
        set_param_line(params, "wetlandSedConc", wetland["sed_conc"], 0.0, 0.01)
    if "fetch" in wetland:
        set_param_line(params, "lakeFetch", wetland["fetch"], 0.0, 1e5)
    if "flat_area" in wetland:
        set_param_line(params, "wetlandFlatArea", wetland["flat_area"], 0.0, 1e7)
    if "settle_vel" in wetland:
        set_param_line(params, "wetlandSettleVel", wetland["settle_vel"], 0.0, 1.0)
    set_param_line(params, "wetlandStorageK", wetland.get("storage_k", STORAGE_K), 600.0, 864000.0)  # s; SUMMA's own default is 3600
    set_param_line(params, "wetlandPoolCooling", wetland.get("pool_cooling", 0.0), 0.0, 10.0)  # K; listed so a rerun can --set it


def wetland_domains(inputs, wetlands, domain):
    """Wetland domains in order (cases.yaml wetland as a list), each wetland_domain's; each entry keeps its HRU index and
    domain slot for wetland_list_params. Returns their hruIds."""
    hrus = []
    for w in wetlands:
        if "hru" not in w:
            raise SystemExit("wetland: each of a list needs its hru")
        hrus.append(wetland_domain(inputs, w, domain))
        with nc4.Dataset(os.path.join(inputs, "coldState.nc")) as c:
            dom_type = np.asarray(c["domType"][0], int)
        with nc4.Dataset(os.path.join(inputs, "attributes.nc")) as a:
            w["_ix"] = int(np.where(np.array(a["hruId"][:]) == hrus[-1])[0][0])
        w["_dom"] = int(np.where(dom_type[w["_ix"]] == 5)[0][-1])
    return hrus


def wetland_list_params(inputs, wetlands):
    """Each wetland's own values of the wetland parameters in trialParams.nc, by domain; a key one lacks takes SUMMA's
    meaning of none (no area to grow to, no next, the mask, no fetch) or localParamInfo.txt's value."""
    with nc4.Dataset(os.path.join(inputs, "coldState.nc")) as c:
        shape = np.asarray(c["domType"][0], int).T.shape  # (dom, hru)
    now = param_defaults(os.path.join(inputs, "localParamInfo.txt"))
    fallback = {"wetlandMaxArea": 0.0, "wetlandFeedsNext": 0.0, "wetlandUseMask": 1.0, "lakeFetch": 0.0, "wetlandFlatArea": 0.0,
                "wetlandSedConc": 0.0}
    first = lambda v: v[0] if isinstance(v, list) else v
    with nc4.Dataset(os.path.join(inputs, "trialParams.nc"), "a") as t:
        if "dom" not in t.dimensions:
            t.createDimension("dom", shape[0])
        for key, name in WETLAND_PARAMS.items():
            if not any(key in w for w in wetlands):
                continue
            value = np.full(shape, fallback.get(name, now.get(name, 0.0)))  # domains that are not wetlands ignore it
            for w in wetlands:
                value[w["_dom"], w["_ix"]] = float(first(w[key])) if key in w else fallback.get(name, now.get(name, np.nan))
                if np.isnan(value[w["_dom"], w["_ix"]]):
                    raise SystemExit(f"wetland: {name} has no value for the wetland in HRU {w['hru']}")
            var = t[name] if name in t.variables else t.createVariable(name, "f8", ("dom", "hru"))
            var[:] = value
    print(f"{inputs}/trialParams.nc: {len(wetlands)} wetlands' parameters by domain")


def param_defaults(path):
    """Each parameter's default value in a localParamInfo.txt."""
    default = {}
    for line in open(path):
        if "|" in line and not line.lstrip().startswith(("!", "'")):
            parts = line.split("|")
            default[parts[0].strip()] = float(parts[1].strip().replace("d", "e").replace("D", "e"))
    return default


def delta_domain(inputs, delta, lake):
    """A second wetland domain in the lake's HRU (add_wetland.py), the braided delta above the lake: it takes the glacier
    runoff and drains to the lake once the lake is open (wetland_trial_params sets its parameters by domain)."""
    with nc4.Dataset(os.path.join(inputs, "attributes.nc")) as a:
        ids, elev = np.array(a["hruId"][:]), np.array(a["elevation"][:], float)
        land = np.array(a["streamSegId"][:]) <= 0
    ix = int(np.where(ids == lake["hru"])[0][0]) if "hru" in lake else int(np.where(land, elev, np.inf).argmin())
    cold = os.path.join(inputs, "coldState.nc")
    args = [f"--{k}={delta[k]}" for k in ("depth", "temp") if k in delta]
    if "contour" in delta or float(delta.get("max_area", 0)) > 0:
        args.append(f"--contour={delta.get('contour', np.sqrt(max(float(delta.get('max_area', 0)), delta['area'])))}")
    subprocess.run([sys.executable, os.path.join(HERE, "add_wetland.py"), cold, cold + ".wet", "--hru", str(ix),
                    "--area", str(delta["area"]), "--elev", str(delta["elevation"]), *args], check=True)
    os.replace(cold + ".wet", cold)
    return int(ids[ix])


def stream_shade_params(inputs, c):
    """streamShadeFrac of each stream HRU in trialParams.nc from the domain's stream_shade.json (stream_shade.py), by its GRU; 0 elsewhere."""
    shade = json.load(open(os.path.join(c["project_dir"], "attributes", "stream_shade.json")))
    with nc4.Dataset(os.path.join(inputs, "attributes.nc")) as a:
        seg, gru, gru_ids = a["streamSegId"][:], a["hru2gruId"][:], list(a["gruId"][:])
    value = np.zeros(len(seg))
    for i in np.flatnonzero(seg > 0):
        value[i] = shade[str(gru_ids.index(gru[i]) + 1)]["shade"]
    set_param_line(os.path.join(inputs, "localParamInfo.txt"), "streamShadeFrac", 0.0, 0.0, 1.0)
    with nc4.Dataset(os.path.join(inputs, "trialParams.nc"), "a") as t:
        var = t["streamShadeFrac"] if "streamShadeFrac" in t.variables else t.createVariable("streamShadeFrac", "f8", ("hru",))
        var[:] = value
    print(f"{inputs}/trialParams.nc: streamShadeFrac of the stream HRUs", " ".join(f"{x:.3f}" for x in value[seg > 0]))


def tundra_snow_params(inputs, k):
    """fixedThermalCond_snow in trialParams.nc: k on the tundra HRUs (MODIS class 19), localParamInfo.txt's value elsewhere."""
    line = next(l for l in open(os.path.join(inputs, "localParamInfo.txt")) if l.split("|")[0].strip() == "fixedThermalCond_snow")
    rest = float(line.split("|")[1].replace("d", "e"))
    with nc4.Dataset(os.path.join(inputs, "trialParams.nc"), "a") as t, nc4.Dataset(os.path.join(inputs, "attributes.nc")) as a:
        dims = ("dom", "hru") if "dom" in t.dimensions else ("hru",)
        name = "fixedThermalCond_snow"
        var = t[name] if name in t.variables else t.createVariable(name, "f8", dims)
        var[:] = np.broadcast_to(np.where(a["vegTypeIndex"][:] == 19, float(k), rest), var.shape)


def fit_trial_params(inputs):
    """trialParams.nc rewritten when it was made for another number of HRUs or domains than the case has."""
    trial, attributes = os.path.join(inputs, "trialParams.nc"), os.path.join(inputs, "attributes.nc")
    with nc4.Dataset(trial) as t, nc4.Dataset(attributes) as a, nc4.Dataset(os.path.join(inputs, "coldState.nc")) as s:
        stale = len(t.dimensions["hru"]) != len(a.dimensions["hru"]) or \
            ("dom" in t.dimensions and len(t.dimensions["dom"]) != len(s.dimensions["dom"]))
    if stale:
        write_trial_params(trial, attributes)


def set_decisions(inputs, decisions):
    """The case's own choices in modelDecisions.txt, each replacing the template's line of that name, commented or not."""
    path = os.path.join(inputs, "modelDecisions.txt")
    lines, left = [], dict(decisions)
    for line in open(path):
        key = line.split()[0].lstrip("!") if line.split() else ""  # a commented line is the default, set by uncommenting
        if key in left:
            line = f"{key:<32}{left.pop(key):<16}!" + line.split("!", 1)[1]
        lines.append(line)
    if left:
        raise SystemExit(f"{path} has no decision {', '.join(left)}")
    open(path, "w").writelines(lines)


def set_canopy_height(inputs, heights):
    """Canopy top and bottom (HVT, HVB, m) of the given MODIS classes in TBL_MPTABLE.TBL's MODIS block, and their HRUs'
    forcing height MHEIGHT_ABOVE the new top, as upland_domain.py sets it."""
    from upland_domain import MHEIGHT_ABOVE
    with nc4.Dataset(os.path.join(inputs, "attributes.nc"), "a") as d:
        veg, m = d["vegTypeIndex"][:], d["mHeight"][:]
        for cls, hb in heights.items():
            m[veg == int(cls)] = float(hb[0]) + MHEIGHT_ABOVE
        d["mHeight"][:] = m
    path = os.path.join(inputs, "TBL_MPTABLE.TBL")
    lines = open(path).read().split("\n")
    block = lines.index("&noah_mp_modis_parameters")
    for key, k in (("HVT", 0), ("HVB", 1)):
        n = next(i for i in range(block, len(lines)) if re.match(rf"\s*{key}\s*=", lines[i]))
        head, values = lines[n].split("=", 1)
        values = values.split(",")
        for cls, hb in heights.items():
            values[int(cls) - 1] = f"{float(hb[k]):7.2f}"
        lines[n] = head + "=" + ",".join(values)
    open(path, "w").write("\n".join(lines))


def build(name, spec, cases_dir):
    """A case's inputs, then the soil parameters that differ by domain type (domain_soil_params.py)."""
    build_inputs(name, spec, cases_dir)
    inputs = os.path.join(os.path.abspath(os.path.join(cases_dir, spec["dest"])), "summa_inputs")
    if "decisions" in spec:
        set_decisions(inputs, spec["decisions"])
    if "canopy_height" in spec:
        set_canopy_height(inputs, spec["canopy_height"])
    soil = spec.get("upland_soil")
    subprocess.run([sys.executable, os.path.join(HERE, "domain_soil_params.py"), inputs]
                   + (["--upland", soil["class"], str(soil["sand"])] if soil else []), check=True)
    if "organic" in spec:
        subprocess.run([sys.executable, os.path.join(HERE, "organic_layer.py"), inputs, "--depth", str(spec["organic"])]
                       + [f"--set={k}={v}" for k, v in spec.get("organic_set", {}).items()], check=True)
    if "ice_rich" in spec:
        subprocess.run([sys.executable, os.path.join(HERE, "soil_ice_rich.py"), inputs, "--frac", str(spec["ice_rich"])], check=True)
    if "permafrost" in spec:
        table = os.path.join(load_config(os.path.join(HERE, "domains", f"{spec['domain']}.yaml"))["project_dir"],
                             "attributes", "permafrost", "hru_permafrost.csv")
        subprocess.run([sys.executable, os.path.join(HERE, "soil_permafrost.py"), inputs, table, "--source", spec["permafrost"],
                        "--frac", str(spec.get("permafrost_frac", 0.9))], check=True)
    if "delta" in spec:
        wetland_trial_params(inputs, spec["wetland"], spec["delta"])
    for part in spec.get("merge", []):  # a merged part's lake and delta (one part may have them)
        if "delta" in part:
            wetland_param_lines(os.path.join(inputs, "localParamInfo.txt"), part["wetland"])
            wetland_trial_params(inputs, part["wetland"], part["delta"])
    if isinstance(spec.get("wetland"), list):
        wetland_list_params(inputs, spec["wetland"])
    if spec.get("glacier_k") == "length":
        glacier_k_by_length(inputs, load_config(os.path.join(HERE, "domains", f"{spec['domain']}.yaml")))
    if "tundra_snow_k" in spec:
        tundra_snow_params(inputs, spec["tundra_snow_k"])
    if spec.get("stream_shade") == "maps":
        stream_shade_params(inputs, load_config(os.path.join(HERE, "domains", f"{spec['domain']}.yaml")))


def glacier_k_by_length(inputs, c):
    """glacStor_kIce, kSnow and kFirn of each GRU in trialParams.nc: basinParamInfo.txt's times the length (RGI Lmax) of the GRU's
    longest glacier over main_glacier's, so a calibration searches one spatial multiplier of each. A GRU's glaciers are its
    `glaciers` in the YAML, or without them those on its grids (gridId of attributes.nc); one without glaciers keeps the ratio 1."""
    import geopandas as gpd
    path = glob.glob(os.path.join(HERE, c["data"]["rgi"], "*rgi60*", "*rgi60*.shp"))[0]
    held = [e.get("glaciers") for e in c["grus"]]
    if not any(held):  # gridId is the RGI 6.0 region and number
        with nc4.Dataset(os.path.join(inputs, "attributes.nc")) as a:
            on = {int(u): np.ma.filled(a["gridId"][:, k], 0).astype(int) for k, u in enumerate(a["gruId"][:])}
        held = [[f"RGI60-{g // 100000:02d}.{g % 100000:05d}" for g in on[u + 1] if g > 0] for u in range(len(held))]
    names = sorted({g for e in held for g in e or []} | {c["main_glacier"]})
    length = gpd.read_file(path, where=f"RGIId in ({', '.join(repr(n) for n in names)})", ignore_geometry=True).set_index("RGIId")["Lmax"]
    ratio = np.array([max(length[g] for g in e) / length[c["main_glacier"]] if e else 1.0 for e in held])
    with nc4.Dataset(os.path.join(inputs, "trialParams.nc"), "a") as t:
        ratio = ratio[np.asarray(t["gruId"][:], int) - 1]
        for line in open(os.path.join(inputs, "basinParamInfo.txt")):
            name = line.split("|")[0].strip()
            if name.startswith("glacStor_k"):  # its lower limit takes the smallest glacier's k too
                var = t[name] if name in t.variables else t.createVariable(name, "f8", ("gru",))
                var[:] = float(line.split("|")[1].strip().replace("d", "e")) * ratio
    path = os.path.join(inputs, "basinParamInfo.txt")
    lines = open(path).read().splitlines(True)
    marked = any("scaled lower limit" in l for l in lines)
    for n, line in enumerate(lines):
        if line.split("|")[0].strip().startswith("glacStor_k") and not marked:
            q = line.rstrip("\n").split("|")
            low = float(q[2].replace("d", "e")) * ratio.min() / 3.0
            lines[n] = f"{q[0]}|{q[1]}| {low:12.4f} |{q[3]}\n"
    if not marked:
        lines.insert(0, "! glacStor_k scaled lower limit (glacier_k: length)\n")
        open(path, "w").writelines(lines)
    print(f"{inputs}/trialParams.nc: glacStor_k of each GRU x", " ".join(f"{x:.3f}" for x in ratio))


# wetland keys of cases.yaml and the SUMMA parameters they set
WETLAND_PARAMS = {"outlet_depth": "wetlandMinDepth", "max_area": "wetlandMaxArea", "shape": "wetlandShape",
                  "flat_area": "wetlandFlatArea", "storage_k": "wetlandStorageK", "sed_conc": "wetlandSedConc",
                  "settle_vel": "wetlandSettleVel", "fetch": "lakeFetch", "feeds_next": "wetlandFeedsNext",
                  "use_mask": "wetlandUseMask"}


def wetland_trial_params(inputs, lake, delta):
    """The lake's and the delta's own values of the wetland parameters in trialParams.nc, by domain: the delta is the
    later wetland domain of their HRU. A key one of them lacks takes localParamInfo.txt's value, which the lake set."""
    with nc4.Dataset(os.path.join(inputs, "coldState.nc")) as c:
        dom_type = np.asarray(c["domType"][0], int)  # (hru, dom)
    hru, dom = np.where(dom_type == 5)
    if len(hru) != 2 or hru[0] != hru[1]:
        raise SystemExit(f"delta: expected the lake and the delta in one HRU, found wetlands at {list(zip(hru, dom))}")
    default = {}
    for line in open(os.path.join(inputs, "localParamInfo.txt")):
        if "|" in line and not line.lstrip().startswith(("!", "'")):
            parts = line.split("|")
            default[parts[0].strip()] = float(parts[1].strip().replace("d", "e").replace("D", "e"))
    lake = dict(lake, feeds_next=lake.get("feeds_next", 0), use_mask=lake.get("use_mask", 1))
    delta = dict(delta, feeds_next=delta.get("feeds_next", 1), use_mask=delta.get("use_mask", 0))
    first = lambda v: v[0] if isinstance(v, list) else v
    with nc4.Dataset(os.path.join(inputs, "trialParams.nc"), "a") as t:
        if "dom" not in t.dimensions:
            t.createDimension("dom", dom_type.shape[1])
        for key, name in WETLAND_PARAMS.items():
            if key not in lake and key not in delta:
                continue
            base = default.get(name, {"wetlandFeedsNext": 0.0, "wetlandUseMask": 1.0, "lakeFetch": 0.0}.get(name))
            if base is None:
                raise SystemExit(f"delta: {name} has no value in localParamInfo.txt to fill the other domains")
            value = np.full(dom_type.T.shape, base)
            value[dom[0], hru[0]] = float(first(lake.get(key, base)))
            value[dom[1], hru[1]] = float(first(delta.get(key, base)))
            var = t[name] if name in t.variables else t.createVariable(name, "f8", ("dom", "hru"))
            var[:] = value
    print(f"{inputs}/trialParams.nc: lake (dom {dom[0] + 1}) and delta (dom {dom[1] + 1}) wetland parameters by domain")


def build_inputs(name, spec, cases_dir):
    dest = os.path.abspath(os.path.join(cases_dir, spec["dest"]))
    inputs = os.path.join(dest, "summa_inputs")
    template = os.path.abspath(os.path.join(cases_dir, spec["template"])) if "template" in spec else None
    if not os.path.isdir(inputs):
        shutil.copytree(template, inputs, ignore=shutil.ignore_patterns("attributes.nc", "coldState.nc", "forcingFileList.txt"))
    for table in glob.glob(os.path.join(template, "TBL_*.TBL")) if template else []:  # a rebuild takes the template's tables too
        shutil.copy(table, inputs)
    if os.path.exists(os.path.join(inputs, "coldState_cold.nc")):  # spinup.py would start from the old domain's state
        os.remove(os.path.join(inputs, "coldState_cold.nc"))
    if os.path.exists(os.path.join(inputs, "trialParams_noOrganic.nc")):  # organic_layer.py lays its mat on this one again
        os.replace(os.path.join(inputs, "trialParams_noOrganic.nc"), os.path.join(inputs, "trialParams.nc"))
    months = months_between(spec["first_month"], spec["last_month"])
    copy_forcing = spec.get("copy_forcing", True)
    with tempfile.TemporaryDirectory() as tmp:
        if "merge" in spec:
            parts = []  # (config, folder with attributes.nc, coldState.nc, trialParams.nc and forcing/, topology or None)
            for k, part in enumerate(spec["merge"]):
                out = os.path.join(tmp, part["domain"])
                c = domain_cold_state(part["domain"], spec["first_month"], out)
                files = forcing_files(forcing_dir_of(c, spec["forcing"]), months)
                if "stream" in part:
                    built = stream_domain(c, spec, part["stream"], spec["first_month"], spec["last_month"], out, files,
                                          forcing_dir_of(c, spec["forcing"]))
                    if "wetland" in part:  # its parameters go into the merged trialParams.nc by domain (build)
                        wetland_domain(os.path.join(built, "summa_inputs"), part["wetland"], part["domain"], param_lines=False)
                    if "delta" in part:
                        delta_domain(os.path.join(built, "summa_inputs"), part["delta"], part["wetland"])
                    parts.append((c, os.path.join(built, "summa_inputs"), sorted(glob.glob(os.path.join(built, "forcing", "*.nc"))),
                                  os.path.join(built, "topology.nc")))
                else:
                    shutil.copy(os.path.join(out, "attributes_glac.nc"), os.path.join(out, "attributes.nc"))
                    shutil.copy(os.path.join(out, "coldstate_glac.nc"), os.path.join(out, "coldState.nc"))
                    shutil.copy(os.path.join(c["project_dir"], "settings", "SUMMA", "trialParams.nc"), os.path.join(out, "trialParams.nc"))
                    parts.append((c, out, files, None))
            offsets, n = [], 0
            for _, folder, _, _ in parts:
                offsets.append(n)
                with nc4.Dataset(os.path.join(folder, "attributes.nc")) as a:
                    n += len(a.dimensions["hru"])
            shift = summa_shift(offsets)
            for f in ("attributes.nc", "coldState.nc"):
                merge_netcdf([os.path.join(folder, f) for _, folder, _, _ in parts], os.path.join(inputs, f), ("hru", "gru"), shift)
            write_trial_params(os.path.join(inputs, "trialParams.nc"), os.path.join(inputs, "attributes.nc"))
            if spec["forcing"] != "station_corrected":
                set_param_line(os.path.join(inputs, "localParamInfo.txt"), "precipElevGrad", GLACIER_SNOW_GRAD, 0.0, 0.005)
                set_glacier_factors(os.path.join(inputs, "localParamInfo.txt"), True, parts[0][0], spec)
                part_cooling(inputs, [(c, folder) for c, folder, _, _ in parts])
                glacier_snow_shape(inputs, [glacier_part_ratios(c, folder) for c, folder, _, _ in parts])
            if all(top for _, _, _, top in parts):
                merge_netcdf([top for _, _, _, top in parts], os.path.join(dest, "topology.nc"), ("hru", "seg"), topology_shift)
            forcing = os.path.join(dest, "forcing")
            if os.path.isdir(forcing):
                shutil.rmtree(forcing)
            os.makedirs(forcing)
            names = []
            for m, month_files in zip(months, zip(*[files for _, _, files, _ in parts])):
                fname = spec["forcing_name"].format(Y=m[:4], M=m[4:])
                merge_netcdf(month_files, os.path.join(forcing, fname), ("hru",), shift)
                names.append(fname)
            write_file_list(os.path.join(inputs, "forcingFileList.txt"), names)
            print(f"{name}: {len(parts)} domains merged, {len(names)} forcing files in {forcing}")
            return

        c = domain_cold_state(spec["domain"], spec["first_month"], tmp)
        source = forcing_dir_of(c, spec["forcing"])
        files = forcing_files(source, months)
        if "stream" in spec:
            set_precip_grad(inputs, source, c, spec)
            built = stream_domain(c, spec, spec["stream"], spec["first_month"], spec["last_month"], tmp, files, source)
            for f in ("attributes.nc", "coldState.nc", "forcingFileList.txt"):
                shutil.copy(os.path.join(built, "summa_inputs", f), os.path.join(inputs, f))
            shutil.copy(os.path.join(built, "topology.nc"), os.path.join(dest, "topology.nc"))
            routing = os.path.join(dest, "mizuroute.param")
            if not os.path.exists(routing):
                shutil.copy(os.path.join(cases_dir, spec.get("routing", "tests/wolverine/mizuroute.param")), routing)
            if spec.get("wscale"):
                text = open(routing).read()
                open(routing, "w").write(re.sub(r"(?m)^(\s*wscale\s*=\s*)\S+", lambda m: f"{m.group(1)}{spec['wscale']}", text))
            if spec["stream"] != "grus":
                set_reach_width(routing, os.path.join(dest, "topology.nc"), spec["stream"]["width"])
            if "parent" in spec:
                inherit_params(inputs, os.path.join(cases_dir, spec["parent_dest"], "summa_inputs"))
            if spec.get("upland_precip") == "split":  # a rebuild keeps the old inputs: no precipMultip line, which newer SUMMA refuses
                path = os.path.join(inputs, "localParamInfo.txt")
                lines = [l for l in open(path) if l.split("|")[0].strip() != "precipMultip"]
                open(path, "w").writelines(lines)
                set_param_line(path, "liquidPrecipMultip", 1.0, 0.2, 5.0)
            for q, (v, lo, hi) in spec.get("local_params", {}).items():
                set_param_line(os.path.join(inputs, "localParamInfo.txt"), q, v, lo, hi)
            if spec["stream"] != "grus" and "outlet_elevation" in spec["stream"]:  # the reach falls from the glacier front to its outlet
                set_param_line(os.path.join(inputs, "localParamInfo.txt"), "reachOutletElev",
                               spec["stream"]["outlet_elevation"], 0.0, 9000.0)
            if "width_exp" in spec:  # the wetted width follows the flow below the gauge's mean
                basin = os.path.join(inputs, "basinParamInfo.txt")
                set_param_line(basin, "streamWidthExp", spec["width_exp"], 0.0, 0.6)
                set_param_line(basin, "streamRefRunoff", spec["ref_runoff"], 1.0e-9, 1.0e-6)
            if "ref_runoff" in spec:  # each reach's Manning n, Jarrett's form fitted at the gauge
                flow = c.get("observations", {}).get("streamflow") or {}
                gauge = spec.get("gauge") or (f"{flow['source']}:{flow['gauge']}" if flow else None)
                k, count, rows = set_reach_roughness(os.path.join(dest, "topology.nc"), routing, spec["ref_runoff"],
                                                     gauge, spec.get("gauge_reach"))
                print(f"Manning n, coefficient {k:.3f} ({count} gauge measurements): "
                      + ", ".join(f"reach {s} {n:.3f}" for s, n, _ in rows))
            if spec.get("grow") if spec["stream"] == "grus" else spec["stream"].get("grow"):
                subprocess.run([sys.executable, os.path.join(HERE, "reach_dist.py"), os.path.join(inputs, "attributes.nc"),
                                os.path.join(HERE, "domains", f"{spec['domain']}.yaml"), *(["--grus"] if spec["stream"] == "grus" else
                                ["--start", str(spec["stream"].get("grow_from", 0))])], check=True)
            if os.path.isdir(os.path.join(dest, "forcing")):
                shutil.rmtree(os.path.join(dest, "forcing"))
            shutil.copytree(os.path.join(built, "forcing"), os.path.join(dest, "forcing"))
            for key in ("wetland", "delta"):  # flat_area: floor is the valley floor's spread above the outlet (valley_floor.py)
                if isinstance(spec.get(key), dict) and spec[key].get("flat_area") == "floor":
                    from valley_floor import flat_area
                    spec[key] = {**spec[key], "flat_area": round(flat_area(os.path.join(HERE, "domains", f"{spec['domain']}.yaml"))[0], -2)}
                    print(f"{key} flat_area from the valley floor: {spec[key]['flat_area']:.0f} m2 m-1")
            if isinstance(spec.get("wetland"), list):
                wet = f", wetlands in HRUs {wetland_domains(inputs, spec['wetland'], spec['domain'])}"
            else:
                wet = f", wetland in HRU {wetland_domain(inputs, spec['wetland'], spec['domain'])}" if "wetland" in spec else ""
            if "delta" in spec:  # after the lake, so it takes the next domain slot of the same HRU
                wet += f", delta in HRU {delta_domain(inputs, spec['delta'], spec['wetland'])}"
            fit_trial_params(inputs)
            set_glacier_snowfall(inputs, source, c.get("snow_top"), spec.get("upland_snow_grad"))
            print(f"{name}: stream HRU added{wet}, {len(files)} forcing files in {dest}/forcing")
            return
        if "wetland" in spec:
            raise SystemExit(f"{name}: a wetland needs a stream, whose water column it copies")

        set_precip_grad(inputs, source, c, spec)
        shutil.copy(os.path.join(tmp, "attributes_glac.nc"), os.path.join(inputs, "attributes.nc"))
        shutil.copy(os.path.join(tmp, "coldstate_glac.nc"), os.path.join(inputs, "coldState.nc"))
        fit_trial_params(inputs)  # the template may be a case with another number of HRUs, as with a stream HRU
        set_glacier_snowfall(inputs, source, c.get("snow_top"), spec.get("upland_snow_grad"))
        for q, (v, lo, hi) in spec.get("local_params", {}).items():  # parameter lines the template lacks, which a stream case inherits
            set_param_line(os.path.join(inputs, "localParamInfo.txt"), q, v, lo, hi)
        if spec.get("upland_precip") == "total":  # precipMultip, rain and snow: only summa_r12 and summa_r13p have it
            set_param_line(os.path.join(inputs, "localParamInfo.txt"), "precipMultip", 1.0, 0.2, 5.0)
        if spec.get("upland_precip") in ("split", "shared"):  # SUMMA's liquidPrecipMultip, the rain apart from the snow
            set_param_line(os.path.join(inputs, "localParamInfo.txt"), "liquidPrecipMultip", 1.0, 0.2, 5.0)
        write_file_list(os.path.join(inputs, "forcingFileList.txt"), [os.path.basename(f) for f in files])
        if copy_forcing:
            forcing = os.path.join(dest, "forcing")
            if os.path.isdir(forcing):
                shutil.rmtree(forcing)
            os.makedirs(forcing)
            for f in files:
                shutil.copy(f, forcing)
            print(f"{name}: {len(files)} forcing files copied to {forcing}")
        else:
            with open(os.path.join(dest, "forcing_path.txt"), "w") as f:
                f.write(source + "/\n")
            print(f"{name}: forcing read in place from {source}")


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    p.add_argument("cases", help="cases.yaml")
    p.add_argument("names", nargs="*", help="cases to build, default all")
    a = p.parse_args()
    with open(a.cases) as f:
        cases = yaml.safe_load(f)
    cases_dir = os.path.dirname(os.path.abspath(a.cases))
    for name in a.names or cases:
        if "parent" in cases[name]:
            parent = cases[cases[name]["parent"]]
            cases[name]["parent_dest"] = parent["dest"]
            for key in INHERITED:  # the parent's soil and glacier factors, unless the stream case sets its own
                if key in parent:
                    cases[name].setdefault(key, parent[key])
        build(name, proglacial_lakes(apply(cases[name])), cases_dir)


if __name__ == "__main__":
    main()
