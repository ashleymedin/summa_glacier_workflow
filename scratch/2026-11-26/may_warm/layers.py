#!/usr/bin/env python3
"""Where the aquifer water should circulate: trial 79 on gw-temp-hyd (layers.sh), the monthly mean temperature of each soil
and bedrock layer of the upland HRUs over 2016-2026, against the groundwater temperature the gauge asks for. That one is
the reach's non-lake inflow solved from the observed gauge temperature, less the reach's own warming (its outlet minus its
inflow, as modelled), with the lake's outflow at its modelled temperature."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "2026-11-13"))
import glob

import netCDF4 as nc4
import numpy as np
import pandas as pd
import lake_heat as lh

W = os.path.join(HERE, "..", "..", "..")
R = os.path.join(W, "runs/wolverine_stream_delta/stream_cheap_r9_rerun")
LAKE, REACH = (0, 3), (3, 1)  # (HRU, domain) indices
MONTHS = [3, 4, 5, 6, 7, 8, 9, 10, 11]
tobs = lh.obs_series(os.path.join(W, "data/domain_Wolverine/observations/calibration/USGS_15236900_daily_temperature.nc"), "t_obs")
tobs = tobs - 273.15 if tobs.max() > 200 else tobs
tobs = tobs.groupby(tobs.index.normalize()).mean()
day, _ = lh.load(R, "layers")
gauge = (day["T"] - 273.15).groupby(day.index.normalize()).mean()

with nc4.Dataset(glob.glob(os.path.join(R, "sample_79_layers/output/*sample000001_day.nc"))[0]) as d:
    t = lh.times(d).normalize()
    keep = np.asarray(t.year >= 2016)
    g = lambda v, ix: pd.Series(np.ma.filled(np.asarray(d[v][:, ix[0], ix[1]], float), np.nan), t)
    flow = pd.DataFrame({"Tlake": g("scalarStreamTemp_mean", LAKE) - 273.15, "qlake": g("scalarStreamOutflow_mean", LAKE),
                         "qin": g("scalarStreamLatInflow_mean", REACH), "Tin": g("scalarStreamLatInflowTemp_mean", REACH) - 273.15,
                         "Treach": g("scalarStreamTemp_mean", REACH) - 273.15}).groupby(level=0).mean()
    temp, height = np.ma.filled(d["mLayerTemp"][:], np.nan), np.ma.filled(d["mLayerHeight"][:], np.nan)  # (time, midToto, hru, dom)
    area = np.ma.filled(d["DOMarea_mean"][-1], 0)

# the gauge's groundwater: what the non-lake inflow must be for the observed gauge, given the modelled lake and reach warming
f = flow.join(gauge.rename("gauge")).join(tobs.rename("obs"))
f = f[f.index.year >= 2016]
f = f.dropna(subset=["obs"])
f["gw"] = f.qin - f.qlake
f["e_model"] = f.qin * f.Tin - f.qlake * f.Tlake
f["e_needed"] = f.qin * (f.obs - (f.Treach - f.Tin)) - f.qlake * f.Tlake
m = f.groupby(f.index.month).sum()  # flow-weighted over each month's gauged days
need = f.groupby(f.index.month)[["obs", "gauge"]].mean().assign(
    gw_flow=f.gw.groupby(f.index.month).mean(), gw_model=m.e_model / m.gw, gw_needed=m.e_needed / m.gw).reindex(MONTHS)

pd.set_option("display.width", 220)
for h in range(3):
    if area[h, 0] <= 0:
        continue
    rows = {}
    z = height[:, 1:, h, 0]  # written one slot behind the temperatures
    first = np.argmax(z >= 0, axis=1)  # first soil layer, below the snow
    nsoil = int(((z >= 0) & (z < 1e3)).sum(axis=1)[keep].max())
    for k in range(nsoil):
        ix = first + k
        tk, zk = temp[np.arange(len(t)), ix, h, 0], z[np.arange(len(t)), ix]
        s = pd.Series(tk - 273.15, t)[keep]
        rows[f"{np.nanmedian(zk[keep]):5.2f} m"] = s.groupby(s.index.month).mean().reindex(MONTHS)
    print(f"\nHRU {h + 1} upland ({area[h, 0] / 1e6:.1f} km2), layer temperature (degC) by month, layer mid-depth")
    print(pd.DataFrame(rows).T.round(2))
print("\ngroundwater temperature (degC): the model's (non-lake inflow), and what the observed gauge needs")
print(need.round(2).T)
