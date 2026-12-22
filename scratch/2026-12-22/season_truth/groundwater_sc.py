#!/usr/bin/env python3
"""Wolverine's groundwater share from the gauge's specific conductance (two end members), beside the 16t pick's upland and aquifer share of the flow: groundwater_sc.py."""
import glob, io, urllib.request
import netCDF4 as n, numpy as np, pandas as pd
pd.set_option("display.width", 220)
def usgs(p, s="00003"):
    t = urllib.request.urlopen(f"https://waterservices.usgs.gov/nwis/dv/?format=rdb&sites=15236900&parameterCd={p}&statCd={s}&startDT=2016-01-01&endDT=2026-12-01").read().decode()
    x = pd.read_csv(io.StringIO(t), sep="\t", comment="#", dtype=str).iloc[1:]; c = [k for k in x if k.endswith("_" + s)][0]
    return pd.to_numeric(x.set_index(pd.to_datetime(x.datetime))[c], errors="coerce")
def dt(d): return pd.DatetimeIndex(pd.to_datetime(list(n.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True))).round("h"))
X = pd.DataFrame({"SC": usgs("00095"), "Q": usgs("00060") * 0.0283168, "T": usgs("00010")}).dropna(subset=["SC"])
print("days", len(X)); print("SC mean by month and year"); print(X.SC.groupby([X.index.year, X.index.month]).mean().unstack().round(0).to_string()); print("Q"); print(X.Q.groupby([X.index.year, X.index.month]).mean().unstack().round(1).to_string())
X["load"] = X.SC * X.Q; print("SC by flow class"); print(X.groupby(pd.cut(X.Q, [0, .2, .5, 1, 2, 4, 8, 16, 60])).agg({"SC": ["median", "min", "max", "size"], "load": "median", "T": "median"}).round(1).to_string())
d = n.Dataset([x for x in glob.glob("runs/wolverine_stream_delta/onestage_s43_rerun/sample_1048_heat/output/*_day.nc") if "spinup" not in x][0])
j = (dt(d) - pd.Timedelta("1h")).normalize(); V = lambda v: np.ma.filled(d[v + "_mean"][:].astype(float), np.nan)
area = n.Dataset("runs/wolverine_stream_delta/summa_inputs/attributes.nc")["HRUarea"][:].sum(); ty = np.ma.filled(d["domType"][:], -1); r = tuple(np.argwhere(ty == 6)[-1])
M = pd.DataFrame({"mQ": V("scalarStreamOutflow")[:, r[0], r[1]], "mGlac": np.nansum(V("glacierRoutedRunoff").reshape(len(j), -1), 1) * area, "mAqu": np.nansum(V("basin__AquiferBaseflow").reshape(len(j), -1), 1) * area}, index=j)
X = X.join(M); X["mUp"] = X.mQ - X.mGlac
lo = X.SC.quantile(.02)
for hi in (X.SC.quantile(.98), X[X.Q < .5].SC.median()):
    X["f"] = ((X.SC - lo) / (hi - lo)).clip(0, 1); X["Qgw"] = X.f * X.Q; m = X.groupby(X.index.month)[["SC", "Q", "f", "Qgw", "mQ", "mUp", "mAqu"]].mean(); m["mAqu share"] = m.mAqu / m.mQ; m["mUp share"] = m.mUp / m.mQ
    print(f"\nend members {lo:.0f} (melt) and {hi:.0f} (groundwater) uS/cm"); print(m.round(2).to_string())
