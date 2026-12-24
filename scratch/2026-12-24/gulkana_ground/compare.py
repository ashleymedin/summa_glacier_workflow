#!/usr/bin/env python3
"""Two reruns side by side: upland ground temperature at the surface and the deepest layer by water year, flow by month and NSE at the gauge, water-balance terms, scores: compare.py CTL_RUN MAP_RUN"""
import glob, sys, numpy as np, pandas as pd, netCDF4 as nc, xarray as xr
g = lambda r, s: [x for x in glob.glob(f"{r}/output/*{s}.nc") if "spinup" not in x][0]
W = __file__.rsplit("/scratch/", 1)[0] if "/scratch/" in __file__ else "."; obs = xr.open_dataset(f"{W}/data/domain_Gulkana/observations/calibration/USGS_15478040_daily_flow.nc")
o = pd.Series(np.asarray(obs["q_obs"].values, float).ravel(), pd.to_datetime(obs.time.values).normalize()).where(lambda x: x >= 0)
def run(r):
    with nc.Dataset(g(r, "_timestep")) as d:
        t = pd.to_datetime(nc.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False)); wy = np.asarray(t.year + (t.month > 9))
        T = np.ma.filled(d["mLayerTemp"][::12, :, :, 0], np.nan); Q = pd.Series(np.ma.filled(d["averageRoutedRunoff"][:, 0], np.nan), t - pd.Timedelta("1h"))
    T[np.abs(T) > 9000] = np.nan; T[T < 100] = np.nan; n = np.isfinite(T).sum(1); k = np.arange(T.shape[0])[:, None]; h = np.arange(T.shape[2])
    deep = pd.DataFrame(T[k, n - 1, h] - 273.16).groupby(wy[::12]).mean(); top = pd.DataFrame(T[k, n - 8, h] - 273.16).groupby(wy[::12]).mean()
    with nc.Dataset(g(r, "_day")) as d:
        f = {}
        for v in ("scalarSoilDrainage", "scalarSurfaceRunoff", "scalarAquiferBaseflow", "scalarTotalET", "scalarRainPlusMelt", "scalarTotalSoilIce"):
            v2 = v if v in d.variables else v + "_mean"; x = np.ma.filled(d[v2][:].astype(float), np.nan); x = x[..., 0] if x.ndim == 3 else x; x[np.abs(x) > 9000] = np.nan
            u = d[v2].units; c, lab = (1, u) if "Ice" in v else (31.557e6 if u.startswith("kg") else 31.557e9, "mm/yr")
            f[f"{v} {lab}"] = np.nanmean(x.reshape(-1, 3), 0) * c
    with nc.Dataset(glob.glob(f"{r}/output/*_calibration.nc")[0]) as d: s = {v: np.ma.filled(d[v][:], np.nan).ravel()[:4] for v in d.variables if v.startswith(("objective", "obj"))}
    return deep, top, Q.groupby(Q.index.normalize()).mean(), f, s
A = {k: run(r) for k, r in zip(("ctl", "map"), sys.argv[1:3])}
with nc.Dataset(glob.glob(sys.argv[2] + "_settings/attributes.nc")[0]) as d: area = float(d["HRUarea"][:].sum())
for i, nm in enumerate(("deepest layer (3.25 m)", "surface layer")):
    print("\n" + nm); print(pd.concat({f"HRU{h+1} {k}": A[k][i][h] for h in range(3) for k in A}, axis=1).round(1).T.to_string())
m = {}
for k in A:
    q = pd.concat([A[k][2] * area, o], axis=1, keys=["s", "o"]).dropna()
    for nm, x in (("cal", q[q.index < "2015-10-01"]), ("eval", q[q.index >= "2015-10-01"])): print(f"{k} {nm} NSE {1-((x.s-x.o)**2).sum()/((x.o-x.o.mean())**2).sum():.3f} volume {x.s.sum()/x.o.sum():.3f} days {len(x)}")
    m["gauge"] = q.o.groupby(q.index.month).mean(); m[k] = q.s.groupby(q.index.month).mean()
print(pd.DataFrame(m).round(2).T.to_string())
for v in A["ctl"][3]: print(f"{v:32s}", *(f"{k} {np.round(A[k][3][v], 1)}" for k in A))
for k in A: print(k, A[k][4])
