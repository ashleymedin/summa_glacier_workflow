#!/usr/bin/env python3
"""Monthly heat sources of the gauge reach and the wetland from a rerun written with rerun_picks.sh, over the gauge's temperature days: heat_terms.py <rerun folder> <obs.nc>."""
import glob, sys
import netCDF4 as n, numpy as np, pandas as pd
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60)
def dt(d): return pd.DatetimeIndex(pd.to_datetime(list(n.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True))).round("h"))
d = n.Dataset([x for x in glob.glob(sys.argv[1] + "/output/*_day.nc") if "spinup" not in x][0])
i = dt(d); i = (i - pd.Timedelta("1h")).normalize()
o = n.Dataset(sys.argv[2]); T = pd.Series(np.ma.filled(o["t_obs"][:].astype(float).ravel(), np.nan), index=dt(o).normalize()).dropna()
V = {v: np.ma.filled(d[v][:].astype(float), np.nan) for v in d.variables if v.endswith("_mean") and d[v].ndim == 3}
dom = d["domType"][:]; print("domType\n", dom)
for h in range(dom.shape[0]):
    for k in range(dom.shape[1]):
        X = pd.DataFrame({v[:-5].replace("scalar", ""): np.where(V[v][:, h, k] > -900, V[v][:, h, k], np.nan) for v in V}, index=i)
        if X.notna().sum().sum() == 0 or np.nanmax(X["DOMarea"]) <= 0: continue
        for c in X: X[c] -= 273.15 if c.endswith("Temp") else 0
        for c in ("AquiferBaseflow", "AquiferRecharge", "StreamSfcInflow"):
            if c in X: X[c] *= X["DOMarea"]
        X = X.dropna(axis=1, how="all"); X = X.loc[:, (X != 0).any()]
        m = X[X.index.isin(T.index)]; m = m.groupby(m.index.month).mean()
        print(f"\n== hru {h} dom {k} type {dom[h, k]} (flows m3/s)"); print(m.T.to_string(float_format=lambda x: f"{x:.3f}"))
        if h == 0: print("July-Sept area by year", X["DOMarea"][X.index.month == 8].groupby(X.index[X.index.month == 8].year).mean().round(0).to_dict())
