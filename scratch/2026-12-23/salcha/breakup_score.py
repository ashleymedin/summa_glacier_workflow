#!/usr/bin/env python3
"""Day the ice leaves the gauge reach each spring in breakup_years.py's runs, against the last ice-affected day at USGS 15484000.

    scratch/2026-12-23/salcha/breakup_score.py runs/salcha_general_stream_valley/breakup_slowaq off 0 0.5 1 1.5
"""
import sys

import numpy as np
import pandas as pd
import xarray as xr

HRU = 37  # tenth reach, the outlet at the gauge
root, *ratios = sys.argv[1:]
a = xr.open_dataset("runs/salcha_general_stream_valley/summa_inputs/attributes.nc")
assert a.hru2gruId.values[HRU] == 10
obs = pd.read_csv("data/domain_SalchaValley/observations/breakup/breakup_dates.csv", parse_dates=["usgs_ice_end"]).set_index("water_year").usgs_ice_end
out, detail = {"observed": obs}, {}
for r in ratios:
    d = xr.open_dataset(f"{root}/ratio_{r}/output/salcha_general_stream_valley_day.nc").isel(hru=HRU, dom=1)
    t = (pd.to_datetime(d.time.values) - pd.Timedelta(hours=12)).normalize()
    f = lambda v: pd.Series(d[v + "_mean"].where(np.abs(d[v + "_mean"]) < 1e8).where(lambda x: x > -9000).values, t).fillna(0)
    ice, run, dep = f("scalarLakeIceThick"), f("scalarStreamIceRun") * 86400, f("scalarStreamDepth")
    last, rows = {}, {}
    for y in obs.index:
        i = ice[f"{y}-01-01":f"{y}-07-31"]
        if len(i) < 180:
            continue
        on = i[i > 0.01]
        last[y] = on.index[-1] if len(on) else pd.NaT
        s = run[f"{y}-03-01":f"{y}-07-31"]
        rows[y] = (round(i.max(), 2), round(s.sum()), s.idxmax().strftime("%m-%d") if s.max() > 1 else "-", round(dep[f"{y}-03"].mean(), 2))
    out[r] = pd.Series(last); detail[r] = pd.DataFrame(rows, index=["max ice m", "ice run kg/m2", "largest run", "Mar depth m"]).T
t = pd.DataFrame(out)
e = pd.DataFrame({r: (t[r] - t.observed).dt.days for r in ratios})
print(pd.concat([t.apply(lambda c: c.dt.strftime("%d %b")), e.add_prefix("err ")], axis=1).to_string())
print(pd.DataFrame({"n": e.count(), "bias d": e.mean(), "MAE d": e.abs().mean(), "RMSE d": (e ** 2).mean() ** .5, "corr": [np.corrcoef(*(pd.concat([t[r].dt.dayofyear, t.observed.dt.dayofyear], axis=1).dropna().values.T))[0, 1] for r in ratios]}).round(2).to_string())
for r in ratios:
    print(f"\nratio {r}\n", detail[r].to_string())
