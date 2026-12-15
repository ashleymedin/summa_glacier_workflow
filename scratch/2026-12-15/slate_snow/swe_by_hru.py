#!/usr/bin/env python3
"""Modelled SWE at HRU 7 against the basin mean, and both against SNOTEL 958 and SWEML, WY2006-15 Feb-Apr means and annual peaks."""
import sys
import numpy as np, pandas as pd, xarray as xr
OBS = "data/domain_SlateCreek/observations/calibration/"
def obs(f):
    d = xr.open_dataset(OBS + f)
    t = pd.to_datetime(d.time.values) - pd.Timedelta("1D")
    return pd.Series(d.swe_obs.values, index=t.normalize())
sn, sw = obs("snotel_958_swe.nc"), obs("slatecreek_sweml_swe.nc")
for case, run in [(a.split(":")[0], a.split(":")[1]) for a in sys.argv[1:]]:
    d = xr.open_dataset(run)
    at = xr.open_dataset(f"runs/{case}/summa_inputs/attributes.nc")
    t = pd.to_datetime(d.time.values).normalize()
    sd, da = d.scalarSWE_mean.values, d.DOMarea_mean.values  # (time, hru, dom), domains weighted by area
    ok = (sd > -9000) & np.isfinite(da) & (da > 0)
    s = np.where(ok, sd * da, 0).sum(2) / np.where(ok, da, 0).sum(2)
    ar = at.HRUarea.values
    m = pd.Series((s * ar).sum(1) / ar.sum(), index=t)
    h7 = pd.Series(s[:, 6], index=t)
    lowveg = pd.Series(s[:, [0, 3, 6]] @ ar[[0, 3, 6]] / ar[[0, 3, 6]].sum(), index=t)
    win = (t >= "2005-10-01") & (t <= "2015-09-30") & t.month.isin([2, 3, 4])
    tt = t[win]
    fa = lambda x: np.nanmean(x.groupby(level=0).mean().reindex(tt).values)
    print(case, run.split("/")[-3])
    for name, x in [("HRU7 435m", h7), ("low forest HRUs 1,4,7", lowveg), ("basin", m), ("SNOTEL", sn), ("SWEML", sw)]:
        pk = x[(x.index >= "2005-10-01") & (x.index <= "2015-09-30")]
        pk = pk.groupby(pk.index.year + (pk.index.month >= 10)).max().mean()
        print(f"  {name:22s} Feb-Apr mean {fa(x):6.0f}  mean peak {pk:6.0f} mm")
    for k in range(9):
        x = pd.Series(s[:, k], index=t)
        print(f"  HRU {k+1} {at.elevation.values[k]:5.0f} m Feb-Apr {fa(x):5.0f}")
