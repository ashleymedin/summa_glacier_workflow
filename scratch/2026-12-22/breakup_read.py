#!/usr/bin/env python3
"""Ice and flow at the gauge reach of breakup_test.py's runs, against the gauge."""
import sys
import numpy as np, pandas as pd, xarray as xr
case, reach = sys.argv[1], int(sys.argv[2]); W = f"runs/{case}/breakup_test"
flow = xr.open_dataset(sys.argv[3]).q_obs.to_series()
for r in sys.argv[4:]:
    d = xr.open_dataset(f"{W}/ratio_{r}/output/{case}_day.nc"); h = xr.open_dataset(f"{W}/ratio_{r}/output/{case}_timestep.nc")
    if r == sys.argv[4]: print({k: v.dims for k, v in d.data_vars.items()}); print({k: v.dims for k, v in h.data_vars.items()})
    def s(v):
        x = d[v + "_mean"].where(np.abs(d[v + "_mean"]) < 1e8).where(lambda y: y > -9000)
        return x
    ice, run, dep = s("scalarLakeIceThick"), s("scalarStreamIceRun") * 86400, s("scalarStreamDepth")
    t = pd.to_datetime(d.time.values)
    print(f"== {r}")
    xi = ice.stack(k=[q for q in ice.dims if q != "time"]).dropna("k", how="all")
    for k in range(xi.sizes["k"]):
        i = xi.isel(k=k).to_series().reset_index(drop=True).values
        if xi.k.values[k][1] != 2: continue
        at = xi.k.values[k]; pick = dict(zip([q for q in ice.dims if q != "time"], at))
        rr = run.sel(pick).values; dd = dep.sel(pick).values; fz = s("scalarStreamFrzStage").sel(pick).values
        on = i > 0.01; spring = (t >= "2005-03-01") & (t < "2005-08-01")
        last = t[on & (t < "2005-08-01")][-1].date() if on.any() else None
        big = np.nanargmax(rr) if np.nanmax(rr) > 0 else None
        sp = np.where(spring & (rr > 1))[0]
        print(at, f"max ice {np.nanmax(i):.2f} m on {t[np.nanargmax(i)].date()}, last ice {last}, run total {np.nansum(rr):.0f} kg/m2 days>1: {(rr>1).sum()}, first spring run {t[sp[0]].date() if len(sp) else None}, largest {f'{rr[big]:.0f} on {t[big].date()}' if big is not None else None}, depth Apr {np.nanmean(dd[(t>='2005-04-01')&(t<'2005-04-20')]):.2f} max May {np.nanmax(dd[(t>='2005-04-20')&(t<'2005-06-10')]):.2f}")
