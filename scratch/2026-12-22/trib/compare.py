#!/usr/bin/env python3
"""The tributary test cases against their parent on the same trial: monthly water temperature bias, discharge and water budget, the glacier's mass change, the decade's trend, and the tributary's own temperature beside the Nellie Juan loggers': compare.py [case ...]"""
import glob, sys
import netCDF4 as n, numpy as np, pandas as pd
pd.set_option("display.width", 220); O = "data/domain_Wolverine/observations/"
def dt(d): return pd.DatetimeIndex(pd.to_datetime(list(n.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True))).round("h"))
def ob(f, v): d = n.Dataset(O + f"calibration/USGS_15236900_daily_{f}.nc"); return pd.Series(np.ma.filled(d[v][:].astype(float).ravel(), np.nan), index=dt(d).normalize()).dropna().groupby(level=0).mean()
To, Qo = ob("temperature", "t_obs"), ob("flow", "q_obs"); B, R = {}, {}
nse = lambda o, s: 1 - ((s - o) ** 2).sum() / ((o - o.mean()) ** 2).sum()
for c in ["wolverine_stream_delta"] + (sys.argv[1:] or ["wolverine_stream_trib", "wolverine_stream_trib_dense"]):
    p = f"runs/{c}/onestage_s43_rerun/sample_1048_heat/output/"; f = lambda k: [x for x in glob.glob(p + f"*_{k}.nc") if "spinup" not in x][0]
    h = n.Dataset(f("timestep")); i = dt(h); k = 0; g = lambda v: pd.Series(np.ma.filled(h[v][:].astype(float), np.nan).reshape(len(i), -1)[:, k], index=i)
    def day(s): s = s.resample("24h", offset="9h", label="right", closed="right").mean(); s.index = pd.to_datetime(s.index.strftime("%Y-%m-%d")); return s
    T, Q = day(g("T_reach")) - 273.15, day(g("Q_reach")); b = (T - To).dropna(); q = pd.concat([Qo, Q], axis=1, keys=["o", "s"]).dropna()
    d = n.Dataset(f("day")); gm = pd.Series(np.ma.filled(d["basin__GlacierMassChange_mean"][:, 0].astype(float), np.nan), index=dt(d)) * 86400
    y = lambda m, s: round(float(np.polyfit(*(lambda z: (z.index, z.values))(s[(s.index.month == m) & s.index.isin(To.index)].groupby(lambda t: t.year).mean().dropna()), 1)[0] * 10), 2)
    B[c] = b.groupby(b.index.month).mean(); cal, held = q[q.index < "2015-10-01"], q[q.index >= "2015-10-01"]
    R[c] = {"T RMSE WY16-22": np.sqrt((b[b.index < "2022-10-01"] ** 2).mean()), "T RMSE WY23-26": np.sqrt((b[b.index >= "2022-10-01"] ** 2).mean()), "T bias": b.mean(), "daily corr of T": np.corrcoef(T.reindex(b.index), To.reindex(b.index))[0, 1],
            "NSE cal": nse(cal.o, cal.s), "NSE held": nse(held.o, held.s), "mean Q all days": Q.mean(), "glacier mm/yr": gm.mean() * 365.25, "June trend K/dec": y(6, T), "July trend": y(7, T)}
    if c != "wolverine_stream_delta":
        D = pd.DataFrame({v: np.ma.filled(d[f"scalar{v}_mean"][:, 7, 1].astype(float), np.nan) for v in ("StreamLatInflow", "StreamLatInflowTemp", "StreamTemp", "StreamDepth", "StreamWetFrac", "StreamFrictionHeat", "GroundAbsorbedSolar", "LWNetGround", "SenHeatGround", "LatHeatGround", "LakeIceThick", "SnowDepth")}, index=(dt(d) - pd.Timedelta("1h")).normalize())
        for v in ("StreamLatInflowTemp", "StreamTemp"): D[v] -= 273.15
        m = D[D.index.isin(To.index)]; m = m.groupby(m.index.month).mean()
        for s in ("tundra", "shrub"):
            z = pd.read_csv(O + f"stream_temperature/nellie_juan_2019-2024/{s}/nellieJuanRiverBasin_waterTemperature_{s}_2019-2024.csv", parse_dates=["DateTime"]).set_index("DateTime").WT_degC.resample("D").mean().dropna(); m[s + " logger"] = z.groupby(z.index.month).mean()
        print(f"\n== {c}, tributary on gauge days"); print(m.T.round(2).to_string())
print("\nwater temperature bias (K)"); print(pd.DataFrame(B).T.round(2).to_string()); print(); print(pd.DataFrame(R).T.round(3).to_string())
