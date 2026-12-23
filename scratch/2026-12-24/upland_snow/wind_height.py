#!/usr/bin/env python3
"""Station wind by height: monthly mean of each basin's stations over their common hours, and the ratio of the upper to the lower: wind_height.py > wind_height.txt"""
import glob, os, itertools, numpy as np, pandas as pd
for dom in ("Wolverine", "Gulkana"):
    S = {}
    for d in sorted(glob.glob(f"data/domain_{dom}/observations/stations/[0-9]*")):
        z = int(os.path.basename(d)); F = []
        for lv in ("LVL2", "LVL1"):
            for f in sorted(glob.glob(f"{d}/{lv}/*15min*.csv") + glob.glob(f"{d}/{lv}/*hourly*.csv")):
                h = pd.read_csv(f, nrows=0).columns; t = next((c for c in h if "UTC" in c or "time" in c.lower()), None)
                if t and "WindSpeed" in h: x = pd.read_csv(f, usecols=[t, "WindSpeed"]); F.append(pd.Series(pd.to_numeric(x["WindSpeed"], errors="coerce").values, pd.to_datetime(x[t], errors="coerce")))
            if F: break
        if not F: print(dom, z, "no wind"); continue
        s = pd.concat(F); s = s[s.index.notna() & (s >= 0) & (s < 60)]; s = s[~s.index.duplicated()].resample("h").mean().dropna()
        zero = (s.rolling(12).max() < .05); s = s[~zero]; S[z] = s; print(dom, z, f"{len(s)} h, {s.index[0].date()} to {s.index[-1].date()}, mean {s.mean():.2f} m/s")
    for a, b in itertools.combinations(sorted(S), 2):
        j = pd.concat([S[a], S[b]], axis=1).dropna(); m = j.groupby(j.index.month).mean()
        if len(j) > 500: print(f"  {b} over {a} m, {len(j)} common h: mean {j.iloc[:, 1].mean():.2f} / {j.iloc[:, 0].mean():.2f} = {j.iloc[:, 1].mean() / j.iloc[:, 0].mean():.2f}; by month " + " ".join(f"{k}:{r.iloc[1] / r.iloc[0]:.2f}" for k, r in m.iterrows()))
