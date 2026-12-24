#!/usr/bin/env python3
"""By month at the gauge: water temperature error (K), flow over gauge, and the aquifer's share of the flow, for reruns: months.py <case>/<name>_rerun/sample_<n>[_label] ..."""
import glob, sys
import netCDF4 as n, numpy as np, pandas as pd, yaml
W = __file__.rsplit("/scratch/", 1)[0]; pd.set_option("display.width", 200)
G = {"wolverine": ("Wolverine", "15236900"), "gulkana": ("Gulkana", "15478040"), "lemon": ("LemonCreek", "15052000")}
def dt(d): return pd.DatetimeIndex(pd.to_datetime([str(x) for x in n.num2date(d["time"][:], d["time"].units)], format="mixed")).round("h")
def ob(b, f, v): d = n.Dataset(f"{W}/data/domain_{G[b][0]}/observations/calibration/USGS_{G[b][1]}_daily_{f}.nc"); return pd.Series(np.ma.filled(d[v][:].astype(float).ravel(), np.nan), index=dt(d).normalize())
def get(files, k, reach, w):  # daily series: the gauge's reach, or the GRUs' area mean
    for f in files:
        with n.Dataset(f) as d:
            v = k if k in d.variables else k + "_mean"
            if v in d.variables and "time" in d[v].dimensions:
                x = np.ma.filled(d[v][:].astype(float), np.nan); x = x if d[v].dimensions[0] == "time" else x.T; x = x.reshape(len(x), -1); x[x < -900] = np.nan
                return pd.Series(x[:, reach - 1] if "reach" in k else x @ w, index=(dt(d) - pd.Timedelta("1h")).normalize()).groupby(level=0).mean()
for r in sys.argv[1:]:
    b = r.split("_")[0]; fs = [f for f in sorted(glob.glob(f"{W}/runs/{r}/output/*.nc")) if not {"spinup", "calibration"} & set(f.rsplit("/", 1)[1].replace(".", "_").split("_"))]
    c = r.split("/")[0]; reach = yaml.safe_load(open(f"{W}/cases.yaml"))[c].get("gauge_reach", 1)
    with n.Dataset(f"{W}/runs/{c}/summa_inputs/attributes.nc") as d: w = np.array([d["HRUarea"][:][d["hru2gruId"][:] == g].sum() for g in d["gruId"][:]])
    area = w.sum(); w = w / area
    T, Q, B, R = (get(fs, k, reach, w) for k in ("T_reach", "Q_reach", "basin__AquiferBaseflow", "averageRoutedRunoff"))
    Q = Q if Q is not None else R * area  # an unrouted case: every GRU's runoff
    o = pd.DataFrame()
    if T is not None:
        x = pd.concat([T - 273.15, ob(b, "temperature", "t_obs")], axis=1, keys=["s", "o"]).dropna(); m = x.groupby(x.index.month)
        o["T gauge"], o["T error"], o["days"] = m.o.mean(), (m.s.mean() - m.o.mean()), m.size(); print(f"\n== {r}: T RMSE {np.sqrt(((x.s-x.o)**2).mean()):.2f}, {x.index[0].date()} on")
    else: print(f"\n== {r}")
    if Q is not None:
        x = pd.concat([Q, ob(b, "flow", "q_obs")], axis=1, keys=["s", "o"]).dropna(); x = x[x.index < "2021"] if b == "lemon" else x; m = x.groupby(x.index.month); o = o.reindex(range(1, 13)); o["Q gauge"], o["Q ratio"] = m.o.mean(), m.s.sum() / m.o.sum()
    if B is not None and R is not None: o = o.reindex(range(1, 13)); o["aquifer share"] = B.groupby(B.index.month).mean() / R.groupby(R.index.month).mean()
    print(o.round(2).T.to_string())
