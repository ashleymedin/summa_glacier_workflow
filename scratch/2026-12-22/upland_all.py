#!/usr/bin/env python3
"""Each 16t pick's gauge flow split into glacier and upland water, the temperature that upland water arrives at (glacier water at 0.01 degC where no lake heats it), and the one that would remove the bias: upland_all.py.
Holds the reach, lakes and glacier water as modelled, and lets the added heat keep to the outlet (surface exchange would take a few percent of it)."""
import glob
import netCDF4 as n, numpy as np, pandas as pd
import contextlib, io, runpy
pd.set_option("display.width", 220)
with contextlib.redirect_stdout(io.StringIO()): S = runpy.run_path(__file__.replace("upland_all", "season_all"))
dt, ob, G = S["dt"], S["ob"], S["G"]
for r in ["wolverine_stream_delta", "wolverine_general_stream", "gulkana_stream", "gulkana_general_stream", "lemon_stream_grus", "lemon_general_stream", "slate_added_stream", "slate_general_stream"]:
    d = n.Dataset([x for x in glob.glob(glob.glob(f"runs/{r}/onestage*_rerun/sample_*_heat")[0] + "/output/*_day.nc") if "spinup" not in x][0])
    a = n.Dataset(f"runs/{r}/summa_inputs/attributes.nc"); i = (dt(d) - pd.Timedelta("1h")).normalize()
    A = a["HRUarea"][:]; gid = a["hru2gruId"][:]; area = np.array([A[gid == g].sum() for g in a["gruId"][:]])
    f = lambda v: np.ma.filled(d[v + "_mean"][:].astype(float), np.nan)
    ty = np.ma.filled(d["domType"][:], -1); R = [tuple(x) for x in np.argwhere(ty == 6)]; L = [tuple(x) for x in np.argwhere(ty == 5)]
    lat, tl = f("scalarStreamLatInflow"), f("scalarStreamLatInflowTemp") - 273.15; o = R[-1]
    Qlat = sum(lat[:, h, k] for h, k in R); Hlat = sum(lat[:, h, k] * tl[:, h, k] for h, k in R)
    Qg = np.nansum(f("glacierRoutedRunoff") * area, axis=1)
    X = pd.DataFrame({"Q": f("scalarStreamOutflow")[:, o[0], o[1]], "Ts": f("scalarStreamTemp")[:, o[0], o[1]] - 273.15, "Qlat": Qlat, "Hlat": Hlat, "Qg": Qg}, index=i)
    X["Hl"] = 0.0
    for g in np.unique(gid):  # the heat each GRU's outlet lake sends on: the one whose inflow others have warmed most
        l = [(h, k) for h, k in L if gid[h] == g]
        if l: h, k = max(l, key=lambda x: np.nanmean(tl[np.isin(i.month, (6, 7, 8)), x[0], x[1]])); X["Hl"] += f("scalarStreamOutflow")[:, h, k] * (f("scalarStreamTemp")[:, h, k] - 273.15)
    dom, u = G[r.split("_")[0]]; X["To"] = ob(dom, u, "temperature", "t_obs"); X = X[X.To.notna() & X.Ts.notna()]
    X["Qu"] = X.Qlat - X.Qg; m = X.groupby(X.index.month).mean(); Hu = m.Hlat - m.Hl; need = (m.To - m.Ts) * m.Q
    print(f"\n== {r}: lakes {L}, reaches {R}"); print(pd.DataFrame({"gauge": m.To, "bias": m.Ts - m.To, "Q": m.Q, "Q lateral": m.Qlat, "Q glacier": m.Qg, "Q upland": m.Qu, "T lateral": m.Hlat / m.Qlat, "T upland": Hu / m.Qu, "T upland needed": (Hu + need) / m.Qu}).round(2).T.to_string())
