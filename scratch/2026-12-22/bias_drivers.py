#!/usr/bin/env python3
"""What the June-September water temperature bias of each glacier basin's 16t pick goes with: the heat missing at the gauge (MW, and W m-2 of the gauge reach), the flow error, and daily correlations within months: bias_drivers.py."""
import contextlib, glob, io, runpy
import netCDF4 as n, numpy as np, pandas as pd
pd.set_option("display.width", 220)
with contextlib.redirect_stdout(io.StringIO()): S = runpy.run_path(__file__.replace("bias_drivers", "season_all"))
dt, ob, G = S["dt"], S["ob"], S["G"]
for r in ["wolverine_stream_delta", "wolverine_general_stream", "gulkana_stream", "gulkana_general_stream", "lemon_stream_grus", "lemon_general_stream"]:
    d = n.Dataset([x for x in glob.glob(glob.glob(f"runs/{r}/onestage*_rerun/sample_*_heat")[0] + "/output/*_day.nc") if "spinup" not in x][0])
    a = n.Dataset(f"runs/{r}/summa_inputs/attributes.nc"); i = (dt(d) - pd.Timedelta("1h")).normalize()
    A = a["HRUarea"][:]; gid = a["hru2gruId"][:]; area = np.array([A[gid == g].sum() for g in a["gruId"][:]])
    f = lambda v: np.ma.filled(d[v + "_mean"][:].astype(float), np.nan)
    h, k = [tuple(x) for x in np.argwhere(np.ma.filled(d["domType"][:], -1) == 6)][-1]; q = lambda v: f("scalarStream" + v)[:, h, k]
    up = np.ma.filled(d["domType"][:], -1) == 1
    rain = np.nansum(np.where(up, f("scalarRainfall") * f("DOMarea"), 0), axis=(1, 2)) / 1000
    X = pd.DataFrame({"Ts": q("Temp") - 273.15, "Qs": q("Outflow"), "Qg": np.nansum(f("glacierRoutedRunoff") * area, axis=1), "sun": f("scalarGroundAbsorbedSolar")[:, h, k], "uprain": rain, "A": f("DOMarea")[:, h, k] * q("WetFrac"), "fr": q("FrictionHeat")}, index=i)
    dom, u = G[r.split("_")[0]]; X["To"] = ob(dom, u, "temperature", "t_obs"); X["Qo"] = ob(dom, u, "flow", "q_obs")
    X = X[X[["To", "Ts", "Qo"]].notna().all(axis=1) & X.index.month.isin([6, 7, 8, 9])]
    X["bias"] = X.Ts - X.To; X["Hmiss"] = 4.18 * (X.To * X.Qo - X.Ts * X.Qs); X["Hmiss_reach"] = X.Hmiss * 1e6 / X.A; X["dQ"] = X.Qs - X.Qo; X["glacfrac"] = X.Qg / X.Qs
    X["fall_warms"] = X.fr * X.A / (4.18e6 * X.Qs)
    m = X.index.month; print(f"\n== {r}"); print(X.groupby(m)[["bias", "Qo", "Qs", "Qg", "uprain", "Hmiss", "Hmiss_reach", "sun", "fall_warms"]].mean().round(2).T.to_string())
    an = X - X.groupby(m).transform("mean"); print("daily corr with bias, month means off:", {c: round(an[c].corr(an.bias), 2) for c in ("To", "Ts", "Qo", "Qs", "dQ", "glacfrac", "sun", "uprain")})
    lo, hi = X.Qo.groupby(m).transform(lambda s: s.quantile(1/3)), X.Qo.groupby(m).transform(lambda s: s.quantile(2/3))
    print("bias at low / mid / high gauged flow:", X.bias[X.Qo < lo].mean().round(2), X.bias[(X.Qo >= lo) & (X.Qo <= hi)].mean().round(2), X.bias[X.Qo > hi].mean().round(2), "| gauge T:", X.To[X.Qo < lo].mean().round(2), X.To[X.Qo > hi].mean().round(2), "model T:", X.Ts[X.Qo < lo].mean().round(2), X.Ts[X.Qo > hi].mean().round(2))
