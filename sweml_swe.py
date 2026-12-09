#!/usr/bin/env python3
"""SWEML gridded snow water equivalent (Seo et al. 2026, Sci. Data 13:739; daily, 0.25 deg, 1980-2020, zenodo.16822772) as a
calibration target: the basin mean of the cells over a domain, each weighted by its share of the basin's area.

The yearly global files in data/external/SWEML/global (SWEML_<year>.nc) are first clipped to Alaska and Canada
(data/external/SWEML/SWEML_AKCA_<year>.nc, float32) and the global file deleted. Writes
<project_dir>/observations/calibration/<name>_sweml_swe.nc as acquire_snotel.py writes a station: swe_obs (kg m-2), one value per
UTC day stamped at its end.

    ./sweml_swe.py domains/slate_creek.yaml slatecreek
"""
import argparse
import glob
import os

import geopandas as gpd
import netCDF4 as nc
import numpy as np
import pandas as pd
import xarray as xr
from shapely.geometry import box

from domain_config import load_config

HERE = os.path.dirname(os.path.abspath(__file__))
SWEML = os.path.join(HERE, "data", "external", "SWEML")
AKCA = dict(lat=slice(84.0, 41.0), lon=slice(-170.0, -52.0))  # Alaska and Canada


def clip_years():
    for f in sorted(glob.glob(os.path.join(SWEML, "global", "SWEML_*.nc"))):
        year = os.path.basename(f)[6:10]
        out = os.path.join(SWEML, f"SWEML_AKCA_{year}.nc")
        try:
            with xr.open_dataset(f) as d:
                c = d["swe"].sel(**AKCA).astype("float32").load()
        except OSError:  # still downloading
            continue
        c.to_dataset().to_netcdf(out, encoding={"swe": {"zlib": True, "complevel": 4, "_FillValue": np.float32(np.nan)}})
        os.remove(f)
        print(f"{out}: {dict(c.sizes)}")


def basin_weights(c, lat, lon):
    """Each cell's share of the basin's area, as a (lat, lon) array."""
    p = c["project_dir"] if os.path.isabs(c["project_dir"]) else os.path.join(HERE, c["project_dir"])
    g = gpd.read_file(os.path.join(p, "shapefiles", "catchment", f"{c['domain']}_GRUs.shp")).to_crs(c["utm_crs"]).union_all()
    w = np.zeros((len(lat), len(lon)))
    x0, y0, x1, y1 = gpd.GeoSeries([g], crs=c["utm_crs"]).to_crs(4326).total_bounds
    for i, la in enumerate(lat):
        for j, lo in enumerate(lon):
            if x0 - 0.25 <= lo <= x1 + 0.25 and y0 - 0.25 <= la <= y1 + 0.25:
                cell = gpd.GeoSeries([box(lo - 0.125, la - 0.125, lo + 0.125, la + 0.125)], crs=4326).to_crs(c["utm_crs"]).iloc[0]
                w[i, j] = cell.intersection(g).area
    return w / w.sum()


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    p.add_argument("domain", help="domain YAML")
    p.add_argument("name", help="file prefix, e.g. slatecreek")
    a = p.parse_args()
    clip_years()
    c = load_config(a.domain)
    files = sorted(glob.glob(os.path.join(SWEML, "SWEML_AKCA_*.nc")))
    with xr.open_dataset(files[0]) as d:
        w = basin_weights(c, d.lat.values, d.lon.values)
    rows = np.argwhere(w > 0)
    print("cells:", ", ".join(f"({float(xr.open_dataset(files[0]).lat[i]):.2f}, {float(xr.open_dataset(files[0]).lon[j]):.2f}) {w[i, j]:.2f}" for i, j in rows))
    series = []
    for f in files:
        with xr.open_dataset(f) as d:
            s = d["swe"].isel(lat=xr.DataArray(rows[:, 0]), lon=xr.DataArray(rows[:, 1])).values  # (time, cell)
            series.append(pd.Series(np.nansum(s * w[rows[:, 0], rows[:, 1]], axis=1) / np.nansum(np.isfinite(s) * w[rows[:, 0], rows[:, 1]], axis=1),
                                    index=pd.to_datetime(d.time.values)))
    q = pd.concat(series).sort_index()
    pdir = c["project_dir"] if os.path.isabs(c["project_dir"]) else os.path.join(HERE, c["project_dir"])
    out = os.path.join(pdir, "observations", "calibration", f"{a.name}_sweml_swe.nc")
    ref = pd.Timestamp("1950-01-01")
    end = ((q.index + pd.Timedelta("1D") - ref) / pd.Timedelta("1min")).astype("int64")
    with nc.Dataset(out, "w") as d:
        d.title = "SWEML snow water equivalent, basin mean, for SUMMA calibration"
        d.source = (f"SWEML (Seo et al. 2026, doi:10.1038/s41597-026-06895-z; zenodo.16822772), 0.25 deg cells over the basin weighted "
                    f"by their share of its area ({len(rows)} cells)")
        d.comment = "Daily values over UTC days, each stamped at the end of its day."
        d.history = f"created {pd.Timestamp.now():%Y-%m-%d} by sweml_swe.py"
        d.createDimension("time", len(q))
        d.createDimension("nbnds", 2)
        t = d.createVariable("time", "i8", ("time",))
        t.standard_name, t.units, t.calendar, t.bounds, t.time_zone = "time", "minutes since 1950-01-01", "standard", "time_bnds", "UTC+0"
        t.comment = "end of the span each value covers"
        t[:] = end
        b = d.createVariable("time_bnds", "i8", ("time", "nbnds"))
        b[:] = np.column_stack([end - 1440, end])
        v = d.createVariable("swe_obs", "f8", ("time",), fill_value=np.nan)
        v.units, v.long_name, v.cell_methods = "kg m-2", "SWEML snow water equivalent, basin mean", "time: mean"
        v[:] = q.values
    print(f"{out}: {q.index[0]:%Y-%m-%d} to {q.index[-1]:%Y-%m-%d}, peak mean {q.groupby(q.index.year).max().mean():.0f} kg m-2")


if __name__ == "__main__":
    main()
