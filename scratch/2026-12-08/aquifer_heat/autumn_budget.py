#!/usr/bin/env python3
"""Trial 133 rerun: the basin's water by season (Jun-Aug, 15 Sep-30 Nov) on the gauge's days, model reach outflow against the
gauge, with rain, snow, glacier melt, surface runoff, aquifer baseflow and the glacier's routed outflow over the basin (m3 s-1), and autumn rain by domain type.

    autumn_budget.py RUN_DIR
"""
import sys
import netCDF4 as nc, numpy as np, pandas as pd

run = sys.argv[1]
d = nc.Dataset(f"{run}/output/wolverine_stream_delta_rank0001_sample000001_day.nc")
when = lambda ds: pd.to_datetime(nc.num2date(ds["time"][:], ds["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True)).normalize()
t = when(d)
A = np.ma.filled(d["DOMarea_mean"][:], 0.0); A = np.where(A > 0, A, 0.0)
dt = np.ma.filled(d["domType"][:], -1)
S = lambda x: pd.Series(x, index=t).groupby(level=0).mean()
vol = lambda v, f=1.0: S((np.ma.filled(d[v][:], 0.0) * A).sum(axis=(1, 2)) * f)
Atot = A[-1].sum()
h, k = np.argwhere(dt == 6)[0]
o = nc.Dataset("/Users/amedin/Research/SummaSundials/summa_glacier_workflow/data/domain_Wolverine/observations/calibration/USGS_15236900_daily_flow.nc")
ob = pd.Series(np.ma.filled(o["q_obs"][:].astype(float), np.nan), index=when(o)).groupby(level=0).mean()
df = pd.DataFrame({"obs": ob, "model": S(np.ma.filled(d["scalarStreamOutflow_mean"][:, h, k], np.nan)),
                   "rain": vol("scalarRainfall_mean", 1e-3), "snow": vol("scalarSnowfall_mean", 1e-3), "gmelt": vol("scalarGlacierMelt_mean"),
                   "surf": S(np.ma.filled(d["basin__SurfaceRunoff_mean"][:, 0], 0.0) * Atot),
                   "base": S(np.ma.filled(d["basin__AquiferBaseflow_mean"][:, 0], 0.0) * Atot),
                   "glac": S(np.ma.filled(d["glacierRoutedRunoff_mean"][:, 0], 0.0) * Atot)}).dropna(subset=["obs", "model"])
df = df[df.index >= "2005-10-01"]
aut = ((df.index.month == 9) & (df.index.day >= 15)) | df.index.month.isin([10, 11])
print(f"basin {Atot / 1e6:.2f} km2")
for name, m in (("Jun-Aug", df.index.month.isin([6, 7, 8])), ("15 Sep-30 Nov", aut)):
    s = df[m]
    print(f"{name}: {len(s)} days; obs {s.obs.mean():.2f}, model {s.model.mean():.2f} | rain {s.rain.mean():.2f}, snow {s.snow.mean():.2f}, "
          f"melt {s.gmelt.mean():.2f} | surface {s.surf.mean():.2f}, baseflow {s.base.mean():.2f}, glacier routed {s.glac.mean():.2f}")
print(df[aut].groupby(df[aut].index.year)[["obs", "model", "rain", "surf", "base", "glac"]].mean().round(2).to_string())
x = np.ma.filled(d["scalarRainfall_mean"][:], 0.0) * A * 1e-3
for ty in sorted(set(dt[dt > 0].ravel())):
    r = S((x * (dt == ty)).sum(axis=(1, 2)))
    print(f"domain type {ty}: {(A[-1] * (dt == ty)).sum() / 1e6:.2f} km2, autumn rain {r.reindex(df[aut].index).mean():.2f} m3 s-1")

# the days flow_low scores: the lower half of the gauge's 15 Sep - 30 Nov days, by month
a = df[aut]
low = a[a.obs <= a.obs.median()]
print("\nlower half of the autumn days, by month (m3 s-1)")
print(low.groupby(low.index.month)[["obs", "model", "base", "glac", "gmelt", "rain", "snow"]].agg("mean").round(2).assign(days=low.groupby(low.index.month).size()).to_string())
