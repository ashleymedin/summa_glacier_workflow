#!/usr/bin/env python3
"""Each upland band's height, snowfall and yearly-least snow in reruns: bands.py <case/round_rerun/sample_n_label> ..."""
import glob, sys, netCDF4 as n, numpy as np, pandas as pd
for r in sys.argv[1:]:
    y = n.Dataset([x for x in glob.glob(f"runs/{r}/output/*_day.nc") if "spinup" not in x][0]); t = pd.to_datetime(n.num2date(y["time"][:], y["time"].units, only_use_cftime_datetimes=False)); wy = lambda i: i.year + (i.month >= 10)
    g = lambda k: pd.DataFrame(np.ma.filled(y[k + "_mean"][:, :, 0].astype(float), np.nan), index=t)["2005-10":"2026-09"]; s, p, z, a = g("scalarSWE"), g("scalarSnowfall") * 86400, g("DOMelev"), g("DOMarea")
    print(r)
    for k in s:
        m = s[k].groupby(wy).min(); c = m.loc[:2015]; print(f"  band {k + 1} {z[k].iloc[0]:.0f}->{z[k].iloc[-1]:.0f} m {a[k].iloc[-1] / 1e6:.1f} km2 snowfall {p[k].groupby(wy).sum().mean():.0f} mm/yr, WY06-15 growth {100 * np.polyfit(c.index, c, 1)[0] / p[k][:'2015-09'].groupby(wy).sum().mean():.0f}%, least snow WY06 {m[2006]:.0f} WY15 {m[2015]:.0f} WY26 {m[2026]:.0f}")
