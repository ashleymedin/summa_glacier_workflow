#!/usr/bin/env python3
"""Lemon applied rain and gauge response against independent precipitation gauges, by month, WY2006-20: events.py <label>"""
import glob, json, sys; import netCDF4 as n, numpy as np, pandas as pd
F = lambda v: np.ma.filled(v[:].astype(float), np.nan); tm = lambda d: pd.to_datetime(n.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False)); dy = lambda t: (t - pd.Timedelta("9h30min")).normalize()
def snotel(s): v = [e for e in json.load(open(f"scratch/2026-12-03/lemon_forcing/prec_{s}.json"))[0]["data"] if e["stationElement"]["elementCode"] == "PRCPSA"][0]["values"]; q = pd.Series({x["date"]: x.get("value") for x in v}, dtype=float) * 25.4; q.index = pd.to_datetime(q.index); return q
a = pd.concat([pd.read_csv(f, usecols=["local_time", "Precip_Incremental"]) for f in sorted(glob.glob("data/domain_LemonCreek/observations/stations/6/LVL2/*.csv"))]); a = a.set_index(pd.to_datetime(a.local_time)).Precip_Incremental.groupby(lambda i: i.normalize()).sum(min_count=1)
o = n.Dataset("data/domain_LemonCreek/observations/calibration/USGS_15052000_daily_flow.nc"); O = pd.Series(F(o["q_obs"]), index=dy(tm(o)))
f = [x for x in glob.glob(f"runs/lemon_stream_grus/onestage_rerun/sample_819_{sys.argv[1]}/output/*_timestep.nc") if "spinup" not in x][0]; d, y = n.Dataset(f), n.Dataset(f.replace("_timestep", "_day")); A = F(y["DOMarea_mean"]); A = np.where((A > 0) & (A < 1e10), A, 0); B = A[0].sum(); Q = np.nan_to_num(F(d["Q_reach"])[:, :, 0]); w = lambda k: (np.nan_to_num(F(y[k + "_mean"])) * A).sum((1, 2)) / B * 86400
t = tm(y).normalize() - pd.Timedelta("1D"); X = pd.DataFrame({"P": w("scalarRainfall") + w("scalarSnowfall"), "R": w("scalarRainfall")}, index=t); X["model"] = pd.Series(Q[:, int(Q.mean(0).argmax())], index=dy(tm(d))).groupby(level=0).mean() * 86400 / B * 1e3; X["gauge"] = O * 86400 / B * 1e3
X["airport"], X["longlake"], X["heen"] = a, snotel(1001), snotel(1270); X = X["2005-10":"2020-09"]
print("applied basin P over gauge catch, common days"); T = {}
for g in ("airport", "longlake", "heen"): K = X[["P", g]].dropna().groupby(lambda i: i.month).agg(["sum", "size"]); T[g] = (K["P"]["sum"] / K[g]["sum"]).round(2); T[g + "_mm"] = (K[g]["sum"] / K[g]["size"] * 30.4).round(0)
T["P_mm"] = (X.P.groupby(X.index.month).mean() * 30.4).round(0); print(pd.DataFrame(T).to_string())
print("day lag of highest correlation of daily change, applied rain and airport, Jul-Sep"); J = X[X.index.month.isin([7, 8, 9])]
for c in ("R", "airport", "longlake"): print(c, {k: [round(X[q].diff().corr(X[c].shift(k)), 2) for q in ("gauge", "model")] for k in (-1, 0, 1, 2)})
print("runoff per mm rain, regression of flow on rain over the last 4 days (sum of lag slopes) with flow 5 days before")
for mo in ([6], [7], [8], [9], [10]):
    r = []
    for c in ("R", "airport", "longlake"):
        for q in ("gauge", "model"): Z = pd.concat([X[c].shift(k) for k in range(5)] + [X[q].shift(5)], axis=1); Z.insert(0, "one", 1.0); W = pd.concat([X[q].rename("q"), Z], axis=1)[X.index.month.isin(mo)].dropna(); b = np.linalg.lstsq(W.iloc[:, 1:].values, W.q.values, rcond=None)[0]; r.append(f"{c}/{q} {b[1:6].sum():.2f}")
    print(mo, r)
