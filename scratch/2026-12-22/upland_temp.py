#!/usr/bin/env python3
"""Wolverine: the temperature the model's upland water arrives at, the one that would match the gauge, the aquifers', and the neighbouring tundra and shrub streams' (Nellie Juan loggers); and the fall the reach is given by year: upland_temp.py <heat rerun folder>."""
import contextlib, glob, io, runpy, sys
import netCDF4 as n, numpy as np, pandas as pd
pd.set_option("display.width", 200)
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(__file__.replace("upland_temp", "season_years"))
X, f, d, i = g["X"], g["g"], g["d"], g["i"]
X["Tin"] = f("scalarStreamLatInflowTemp", 3, 1) - 273.15
X["Qup"] = X.Qs - X.Qlake; X["Hup"] = X.Tin * X.Qs - X.Tlake * X.Qlake; X["Hneed"] = X.Hup + (X.To - X.Ts) * X.Qs
b = sum(f("scalarAquiferBaseflow", h, 0) * f("DOMarea", h, 0) for h in range(3)); X["Qgw"] = b
X["Hgw"] = sum(f("scalarAquiferBaseflow", h, 0) * f("DOMarea", h, 0) * (f("scalarAquiferTemp", h, 0) - 273.15) for h in range(3))
m = X.groupby(X.index.month).mean()
o = pd.DataFrame({"gauge": m.To, "model": m.Ts, "Q": m.Qs, "Q upland": m.Qup, "Q groundwater": m.Qgw, "T groundwater": m.Hgw / m.Qgw, "T upland, model": m.Hup / m.Qup, "T upland, needed": m.Hneed / m.Qup})
D = "data/domain_Wolverine/observations/stream_temperature/nellie_juan_2019-2024/"
for s in ("tundra", "shrub"):
    y = pd.read_csv(D + f"{s}/nellieJuanRiverBasin_waterTemperature_{s}_2019-2024.csv", parse_dates=["DateTime"]).set_index("DateTime").WT_degC.resample("D").mean().dropna(); o[s + " stream"] = y.groupby(y.index.month).mean()
print(o.round(2).to_string())
A = f("DOMarea", 3, 1) * f("scalarStreamWetFrac", 3, 1); Q = f("scalarStreamOutflow", 3, 1); F = f("scalarStreamFrictionHeat", 3, 1)
s = Q > 3; print("fall given to the reach (m) by year:", (F * A / (1000 * 9.81 * Q))[s].groupby(Q.index[s].year).median().round(0).to_dict())
p = pd.DataFrame({"T": (X.Hneed / X.Qup)}); j = X[X.index.month.isin([6, 7, 8])]; y = j.groupby([j.index.year])[["Hneed", "Hup", "Qup"]].mean(); print("June-August upland temperature needed by year", (y.Hneed / y.Qup).round(1).to_dict())
