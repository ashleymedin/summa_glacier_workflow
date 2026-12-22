#!/usr/bin/env python3
"""Whether thawing ground feeds Slate's aquifer: each upland HRU's soil ice, drainage, recharge and deep temperature by year, and which HRUs the winter flow comes from: ice.py <run folder> ..."""
import glob, sys
import netCDF4 as n, numpy as np, pandas as pd
pd.set_option("display.width", 240); pd.set_option("display.max_columns", 40)
for r in sys.argv[1:]:
    y = n.Dataset([x for x in glob.glob(f"runs/{r}/output/*_day.nc") if "spinup" not in x][0]); t = pd.to_datetime(n.num2date(y["time"][:], y["time"].units, only_use_cftime_datetimes=False)); h = np.ma.filled(y["hruId"][:], 0).tolist()
    g = lambda k: np.where(np.abs(z := np.ma.filled(y[k + "_mean"][:, :, 0].astype(float), np.nan)) < 1e8, z, np.nan); A = g("DOMarea"); up = [i for i in range(len(h)) if A[-1, i] > 0]; print(f"\n== {r}"); print("km2", {h[i]: round(A[-1, i] / 1e6, 1) for i in up}, "elev", {h[i]: round(float(y["DOMelev_mean"][-1, i, 0])) for i in up})
    S = {k: pd.DataFrame(g(k)[:, up], index=t, columns=[h[i] for i in up]) for k in ("scalarTotalSoilIce", "scalarTotalSoilLiq", "scalarAquiferRecharge", "scalarAquiferBaseflow", "scalarAquiferStorage", "scalarRainfall", "scalarSnowfall")}; Y = lambda d: d.groupby(d.index.year)
    print("soil ice at its least each year, mm"); print(Y(S["scalarTotalSoilIce"]).min().round(0).iloc[::2].T.to_string()); print("recharge, mm a year"); print((Y(S["scalarAquiferRecharge"]).mean() * 3.156e10).round(0).iloc[::2].T.to_string())
    w = S["scalarAquiferBaseflow"]; w = w[w.index.month.isin([1, 2, 3])] * A[-1, up]; print("Jan-Mar baseflow, m3/s"); print(Y(w).mean().round(3).iloc[::2].T.to_string())
    p = (S["scalarRainfall"] + S["scalarSnowfall"]); print("precip mm/yr", (Y(p).mean() * 86400 * 365.25).mean(axis=1).round(0).iloc[::2].to_dict())
    if "mLayerTemp_mean" in y.variables:
        v = y["mLayerTemp_mean"]; print(v.dimensions, v.shape)
