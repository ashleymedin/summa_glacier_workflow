#!/usr/bin/env python3
"""Lemon Creek's cold June and July: flow and temperature against the gauge by month, the bias by how much too much water the model carries, by air temperature and rain, and what each source brings: junejuly.py <run folder> ..."""
import glob, sys
import netCDF4 as n, numpy as np, pandas as pd
pd.set_option("display.width", 220); pd.set_option("display.max_columns", 30)
tm = lambda d: pd.to_datetime(n.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False)); day = lambda t: (t - pd.Timedelta("9h30min")).normalize()
def ob(k):
    d = n.Dataset(f"data/domain_LemonCreek/observations/calibration/USGS_15052000_daily_{k}.nc"); v = [x for x in d.variables if x.endswith("_obs")][0]; x = pd.Series(np.ma.filled(d[v][:].astype(float), np.nan), index=day(tm(d))); return x - 273.15 if x.max() > 200 else x
Q, T = ob("flow"), ob("temperature")
nse = lambda s, o: 1 - ((s - o) ** 2).sum() / ((o - o.mean()) ** 2).sum()
for r in sys.argv[1:]:
    f = lambda k: [x for x in glob.glob(f"runs/{r}/output/*_{k}.nc") if "spinup" not in x][0]
    d = n.Dataset(f("timestep")); q = np.ma.filled(d["Q_reach"][:, :, 0].astype(float), np.nan); g = int(np.nanmean(q, 0).argmax()); X = pd.DataFrame({"q": q[:, g], "T": np.ma.filled(d["T_reach"][:, g].astype(float), np.nan) - 273.15}, index=day(tm(d))).groupby(level=0).mean().join(Q.rename("Q")).join(T.rename("To"))
    y = n.Dataset(f("day")); td = day(tm(y)) ; A = np.ma.filled(y["DOMarea_mean"][:].astype(float), 0); A = np.where((A > 0) & (A < 1e10), A, 0); h = lambda k: np.where(np.abs(np.ma.filled(y[k][:].astype(float), 0)) < 1e6, np.ma.filled(y[k][:].astype(float), 0), 0)
    rn = [x for x in y.variables if x.startswith("scalarRainfall")][0]; X["rain"] = pd.Series((h(rn) * A).sum((1, 2)) / A.sum((1, 2)) * 86400, index=td).groupby(level=0).mean()
    for k in ("glacierRoutedRunoff_mean", "basin__SurfaceRunoff_mean", "basin__AquiferBaseflow_mean"):
        x = h(k).reshape(len(td), -1); G = A.sum(2); ga = np.array([G[0, :].sum()]); X[k[:14]] = pd.Series(x.mean(1), index=td).groupby(level=0).mean()  # GRU mean depth, for its share only
    print(f"\n== {r}"); c = X["2005-10":"2015-09"].dropna(subset=["q", "Q"]); print("NSE WY06-15 %.2f" % nse(c.q, c.Q), " with June, July only %.2f %.2f" % tuple(nse(c.q[c.index.month == m], c.Q[c.index.month == m]) for m in (6, 7)))
    M = X.dropna(subset=["Q", "q"]).groupby(lambda i: i.month); t = X.dropna(subset=["To", "T", "Q"]); t = t.assign(b=t["T"] - t.To, ratio=t.q / t.Q); print(pd.DataFrame({"flow sim/obs": M.q.sum() / M.Q.sum(), "bias K": t.groupby(t.index.month).b.mean(), "gauge T": t.groupby(t.index.month).To.mean(), "sim/obs on T days": t.groupby(t.index.month).q.sum() / t.groupby(t.index.month).Q.sum()}).round(2).T.to_string())
    for m in (6, 7, 8, 9):
        z = t[t.index.month == m]; print(m, "bias by model/gauge flow", z.groupby(pd.cut(z.ratio, [0, .5, .8, 1.25, 2, 9]), observed=True).b.agg(["mean", "size"]).round(2).T.to_dict(), "wet>10mm %.2f dry<1mm %.2f" % (z.b[z.rain > 10].mean(), z.b[z.rain < 1].mean()), "corr(b, log gauge Q) %.2f" % np.corrcoef(z.b, np.log(z.Q))[0, 1], "gauge T on wet %.2f dry %.2f" % (z.To[z.rain > 10].mean(), z.To[z.rain < 1].mean()))
