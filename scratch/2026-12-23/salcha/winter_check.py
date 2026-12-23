#!/usr/bin/env python3
"""Monthly flow against the gauge, where winter water comes from, and September ground temperature and ice by year, for salcha_general_valley reruns.

    scratch/2026-12-23/salcha/winter_check.py runs/salcha_general_valley/r16_s43_rerun/sample_427_diag [...]     # needs --extra outputs of salcha_diag.sh
"""
import glob
import sys

import numpy as np
import pandas as pd
import xarray as xr

INP = "runs/salcha_general_valley/summa_inputs/"
a = xr.open_dataset(INP + "attributes.nc")
area = a.HRUarea.values
gru_area = pd.Series(area).groupby(a.hru2gruId.values).sum().values
cold = xr.open_dataset(INP + "coldState.nc")
dz = cold.mLayerDepth.values[:, 0, 0] if cold.mLayerDepth.dims[0] == "midToto" else cold.mLayerDepth.values.reshape(-1)[:8]
mid = np.cumsum(dz) - dz / 2
k3 = int(np.argmin(np.abs(mid - 3.0)))
w = area / area.sum()
obs = xr.open_dataset("data/domain_SalchaValley/observations/calibration/USGS_15484000_daily_flow.nc").q_obs.to_series()
obs.index = obs.index.normalize() - pd.Timedelta(days=1)
print("soil layer middles, m:", mid.round(2), "| 3 m layer:", k3)
t0 = cold.mLayerTemp.values.reshape(8, -1)[:, : len(area)] - 273.16
print("cold state, basin mean by layer, C:", (t0 * w).sum(1).round(2), "| share of area <0 C at 3 m:", round(w[t0[k3] < 0].sum(), 2))
for run in sys.argv[1:]:
    f = lambda s: sorted(g for g in glob.glob(f"{run}/output/*{s}.nc") if "spinup" not in g)
    d = xr.open_dataset(f("_day")[0]); h = xr.open_dataset(f("_timestep")[0])
    q = pd.Series((h.averageRoutedRunoff.values * gru_area).sum(1), pd.to_datetime(h.time.values) - pd.Timedelta(minutes=30)).resample("D").mean()
    x = pd.concat([q, obs], axis=1, keys=["mod", "obs"]).dropna()
    c = x[:"2015-09-30"]
    print(f"\n== {run}  {x.index[0].date()} to {x.index[-1].date()}  NSE {1 - ((c['mod'] - c.obs) ** 2).sum() / ((c.obs - c.obs.mean()) ** 2).sum():.3f}"
          f"  volume ratio {c['mod'].mean() / c.obs.mean():.2f}")
    def b(v, scale):  # basin mean of a (time, hru, dom) or (time, gru) variable
        y = d[v + "_mean"].values
        return pd.Series((y[:, :, 0] * w).sum(1) if y.ndim == 3 else (y * gru_area / gru_area.sum()).sum(1), pd.to_datetime(d.time.values) - pd.Timedelta(hours=12)) * scale
    m3s = area.sum()
    t = pd.DataFrame({"mod": x["mod"], "obs": x.obs, "surf": b("basin__SurfaceRunoff", m3s), "aqBase": b("basin__AquiferBaseflow", m3s),
                      "soilDrain": b("scalarSoilDrainage", m3s), "rain+melt": b("scalarRainPlusMelt", m3s), "ET": b("scalarTotalET", m3s / 1000),
                      "aquifer mm": b("scalarAquiferStorage", 1000), "soilLiq mm": b("scalarTotalSoilLiq", 1), "soilIce mm": b("scalarTotalSoilIce", 1), "SWE mm": b("scalarSWE", 1)})
    print(t.groupby(t.index.month).mean().round(1).to_string())
    s = d.mLayerTemp.values[:, :8, :, 0]
    s = np.where((s > 200) & (s < 330), s - 273.16, np.nan)
    tt = pd.to_datetime(d.time.values); sep = (tt.month == 9) & (tt.day <= 15)
    rows = {}
    for y in sorted(set(tt.year[sep])):
        m = np.nanmean(s[sep & (tt.year == y)], axis=0)
        rows[y] = [*(m * w).sum(1).round(2), round(w[m[k3] < 0].sum(), 2), round(t["soilIce mm"][str(y)][lambda z: z.index.month == 9].mean(), 0)]
    print("September ground temperature by layer middle (C), share of area frozen at 3 m, soil ice mm")
    print(pd.DataFrame(rows, index=[f"{z:.2f}m" for z in mid] + ["frozen3m", "ice"]).T.to_string())
