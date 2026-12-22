#!/usr/bin/env python3
"""Where the tributary helps and hurts: RMSE by month and by May, June-September and October-November of each period, the years behind May's bias, the tributary's warming split into its fall and its surface, and the upland aquifers' temperature: months.py."""
import contextlib, io, runpy
import numpy as np, pandas as pd
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path(__file__.replace("months", "compare"))
dt, To = G["dt"], G["To"]; n, glob = G["n"], G["glob"]; E = {}
for c in ("wolverine_stream_delta", "wolverine_stream_trib", "wolverine_stream_trib_dense"):
    f = lambda k: [x for x in glob.glob(f"runs/{c}/onestage_s43_rerun/sample_1048_heat/output/*_{k}.nc") if "spinup" not in x][0]
    h = n.Dataset(f("timestep")); i = dt(h); s = pd.Series(np.ma.filled(h["T_reach"][:].astype(float), np.nan).reshape(len(i), -1)[:, 0], index=i).resample("24h", offset="9h", label="right", closed="right").mean(); s.index = pd.to_datetime(s.index.strftime("%Y-%m-%d"))
    E[c] = (s - 273.15 - To).dropna()
    if c != "wolverine_stream_delta":
        d = n.Dataset(f("day")); v = lambda x, a=7, b=1: np.ma.filled(d[f"{x}_mean"][:, a, b].astype(float), np.nan); q = 4.18e6 * v("scalarStreamLatInflow"); A = v("DOMarea") * v("scalarStreamWetFrac")
        X = pd.DataFrame({"fall MW": v("scalarStreamFrictionHeat") * A / 1e6, "surface MW": sum(v(k) for k in ("scalarGroundAbsorbedSolar", "scalarLWNetGround", "scalarSenHeatGround", "scalarLatHeatGround")) * A / 1e6, "inflow heat MW": q * (v("scalarStreamLatInflowTemp") - 273.15) / 1e6, "outflow heat MW": q * (v("scalarStreamTemp") - 273.15) / 1e6,
                          **{f"aquifer T band {k + 1}": v("scalarAquiferTemp", 4 + k, 0) - 273.15 for k in range(3)}}, index=(dt(d) - pd.Timedelta("1h")).normalize()); X = X[X.index.isin(To.index)]; print("\n" + c); print(X.groupby(X.index.month).mean().T.round(2).to_string())
rm = lambda x: np.sqrt((x ** 2).mean()); S = {"May": (5, 5), "Jun-Sep": (6, 9), "Oct-Nov": (10, 11), "all but May": None}
for lab, a, b in (("WY2016-22", "2015", "2022-09-30"), ("WY2023-26", "2022-10-01", "2027")):
    print("\nRMSE", lab); print(pd.DataFrame({c: {k: rm(z[(z.index.month >= m[0]) & (z.index.month <= m[1])] if m else z[z.index.month != 5]) for k, m in S.items()} | {"days in May": (z.index.month == 5).sum()} for c, e in E.items() for z in [e[a:b]]}).T.round(3).to_string())
print("\nMay bias by year"); print(pd.DataFrame({c: e[e.index.month == 5].groupby(lambda t: t.year).mean() for c, e in E.items()}).T.round(2).to_string())
