#!/usr/bin/env python3
"""How much of Wolverine's warming the real ice front's retreat gives: the width run's daily gauge temperature with the reach's length and fall moved from the modelled front to the imaged one, its own surface flux on the added water and all the added fall kept as heat: lengthen.py <dir with dv_*.rdb> <width m>."""
import contextlib, glob, io, runpy, sys
import netCDF4 as n, numpy as np, pandas as pd
D, W = sys.argv[1], float(sys.argv[2]); st = "data/domain_Wolverine/observations/imagery/s2_stack.npz"; me = __file__; a = sys.argv; sys.argv = ["front.py", st]
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path(me.replace("lengthen", "front"))
sys.argv = a; dt = lambda d: pd.DatetimeIndex(pd.to_datetime(list(n.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True)))).round("h")
Q = G["Q"]; o = Q.groupby(Q.date.dt.year)[["front", "bed"]].median(); print("imaged fronts by year\n", o.T.round(0).to_string()); m = pd.DataFrame(G["M"], index=["front", "bed"]).T
o.loc[2016] = [1000.0, 425.0]; o.loc[2017] = [1150.0, 435.0]  # extrapolated back from 2018-19's retreat: no clear late-summer scene
def dv(s, k): x = pd.read_csv(f"{D}/{s}.rdb", sep="\t", comment="#", dtype=str).iloc[1:]; return pd.to_numeric(x.set_index(pd.to_datetime(x.datetime))[[c for c in x if c.endswith("_" + k)][0]], errors="coerce")
p = glob.glob("runs/wolverine_stream_w/onestage_s43_rerun/sample_1048_heat/output/*.nc"); f = lambda k: n.Dataset([x for x in p if x.endswith(f"_{k}.nc") and "spinup" not in x][0])
h, d = f("timestep"), f("day"); i = (dt(h) - pd.Timedelta("9h30min")).normalize(); T = pd.Series(np.ma.filled(h["T_reach"][:].astype(float), np.nan).reshape(len(i), -1)[:, -1] - 273.15, index=i).groupby(level=0).mean(); v = lambda k: np.ma.filled(d[k + "_mean"][:, 3, 1].astype(float), np.nan)
X = pd.DataFrame({"flux": sum(v(k) for k in ("scalarGroundAbsorbedSolar", "scalarLWNetGround", "scalarSenHeatGround", "scalarLatHeatGround")), "q": v("scalarStreamOutflow")}, index=(dt(d) - pd.Timedelta("1h")).normalize()).join(T.rename("w")).join(dv("dv_00003", "00003").rename("obs")).dropna()
yr = X.index.year + X.index.dayofyear / 365.25; I = lambda t, c: np.interp(yr, t.index.values.astype(float) + .75, t[c].values.astype(float)); o, m = o.sort_index(), m.sort_index()
X["fall"] = 9.81 * (I(o, "bed") - I(m, "bed")) / 4186; X["surface"] = X.flux * W * (I(o, "front") - I(m, "front")) / (4.186e6 * X.q.clip(lower=.5)); X["w+real front"] = X.w + X.fall + X.surface
for k in (6, 7, 8, 9):
    Y = X[X.index.month == k].groupby(lambda q: q.year).mean(); t = lambda c: np.polyfit(Y.index, Y[c], 1)[0] * 10; print(f"month {k} trend K/decade: gauge {t('obs'):.2f}, width run {t('w'):.2f}, with the real front {t('w+real front'):.2f} (fall {t('fall'):.2f}, surface {t('surface'):.2f}); bias {(Y.w - Y.obs).mean():.2f} to {(Y['w+real front'] - Y.obs).mean():.2f}")
s = X[X.index.month.isin([6, 7, 8, 9])]; print("Jun-Sep bias by year"); print(pd.DataFrame({"width run": s.w - s.obs, "real front": s["w+real front"] - s.obs}).groupby(lambda q: q.year).mean().round(2).T.to_string()); r = lambda e: np.sqrt((e ** 2).mean()); print("RMSE Jun-Sep", round(r(s.w - s.obs), 3), round(r(s["w+real front"] - s.obs), 3))
