#!/usr/bin/env python3
"""Winter and summer glacier balance bias (mm), discharge NSE and monthly flow over the gauge, calibration (to Sep 2015) and after: winter.py <case>/<folder>/sample_<n>..."""
import glob, os, sys
import netCDF4 as nc, numpy as np, pandas as pd
R = os.path.abspath(__file__).rsplit("/scratch/", 1)[0] + "/runs/"
def series(p, g):
    f = [x for x in glob.glob(f"{R}{p}/output/*_timestep.nc") if "spinup" not in x][0]; e = nc.Dataset(f)["evaluation"]
    if g not in e.groups: return None
    e = e[g]; t = pd.to_datetime([str(x) for x in nc.num2date(e["time"][:], e["time"].units)], format="mixed").round("h").normalize()
    return pd.DataFrame({k: np.ma.filled(e[k][:].astype(float), np.nan).ravel() for k in ("obs", "sim")}, index=t).dropna()
for p in sys.argv[1:]:
    q, m = series(p, "discharge"), series(p, "mass_balance"); print("==", p)
    for n, f in (("cal ", lambda x: x[x.index < "2015-10-01"]), ("held", lambda x: x[x.index >= "2015-10-01"])):
        if m is not None:
            b = f(m); W, S = b[b.obs > 0], b[b.obs < 0]; print(n, f"balance RMSE {np.sqrt(((b.sim - b.obs) ** 2).mean()):.0f}  winter {(W.sim - W.obs).mean():+.0f} ({(W.sim - W.obs).mean() / W.obs.mean():+.0%}, {(W.sim > W.obs).sum()} of {len(W)} years high)  summer {(S.sim - S.obs).mean():+.0f}", end="  ")
        a = f(q); g = a.groupby(a.index.month).sum(); print(f"NSE {1 - ((a.sim - a.obs) ** 2).sum() / ((a.obs - a.obs.mean()) ** 2).sum():.3f}  flow May-Sep", (g.sim / g.obs).round(2).loc[5:9].tolist())
