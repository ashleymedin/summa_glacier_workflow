#!/usr/bin/env python3
"""Daily maximum, minimum and range of the water temperature at Wolverine's gauge, observed (USGS daily values, <dir>/dv_0000{1,2}.rdb) and in the 16t pick and the tributary runs, by month and year, and the modelled reach's length and lowest ice: diurnal.py <dir>."""
import glob, sys
import netCDF4 as n, numpy as np, pandas as pd
pd.set_option("display.width", 220)
def dt(d): return pd.DatetimeIndex(pd.to_datetime(list(n.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True))).round("h"))
def dv(s): x = pd.read_csv(f"{sys.argv[1]}/dv_{s}.rdb", sep="\t", comment="#", dtype=str).iloc[1:]; return pd.to_numeric(x.set_index(pd.to_datetime(x.datetime))[[k for k in x if k.endswith("_" + s)][0]], errors="coerce")
O = pd.DataFrame({"max obs": dv("00001"), "min obs": dv("00002")}).dropna()
C = sys.argv[2:] or ["delta", "trib", "trib_dense"]
for c in C:
    h = n.Dataset([x for x in glob.glob(f"runs/wolverine_stream_{c}/onestage_s43_rerun/sample_1048_heat/output/*_timestep.nc") if "spinup" not in x][0])
    s = pd.Series(np.ma.filled(h["T_reach"][:].astype(float), np.nan).reshape(len(h["time"]), -1)[:, 0 if "trib" in c else -1] - 273.15, index=dt(h) - pd.Timedelta("9h")); g = s.groupby(s.index.normalize()); O["max " + c], O["min " + c] = g.max(), g.min()
O = O.dropna()
for k in ["obs"] + C: O["range " + k] = O["max " + k] - O["min " + k]
for m in (5, 6, 7, 8, 9, 10):
    Y = O[O.index.month == m]; Y = Y.groupby(Y.index.year).mean(); t = Y.index.values; se = lambda y: np.sqrt(((y - np.polyval(np.polyfit(t, y, 1), t)) ** 2).sum() / (len(t) - 2) / ((t - t.mean()) ** 2).sum()) * 10
    Y = Y.T.round(2); Y["mean"] = O[O.index.month == m].mean(); Z = O[O.index.month == m].groupby(lambda q: q.year).mean(); Y["trend/dec"] = [np.polyfit(t, Z[k], 1)[0] * 10 for k in Z]; Y["se"] = [se(Z[k].values) for k in Z]; print(f"\nmonth {m}"); print(Y.round(2).to_string())
