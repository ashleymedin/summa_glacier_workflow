"""Daily discharge of one pick on its glacier case and its stream case, from the aligned series: NSE by season and water year.
    python compare_q.py <glacier sample dir> <stream sample dir> [...more glacier/stream pairs]"""
import sys, glob
import netCDF4 as nc4, numpy as np, pandas as pd

def series(d):
    with nc4.Dataset(glob.glob(f"{d}/output/*_rank0001_sample000001_timestep.nc")[0]) as f:
        g = f.groups["evaluation"].groups["discharge"]
        t = nc4.num2date(g["time"][:], g["time"].units, only_use_cftime_datetimes=False)
        return pd.DataFrame({"obs": g["obs"][:].filled(np.nan), "sim": g["sim"][:].filled(np.nan)}, index=pd.DatetimeIndex(t))

def nse(o, s):
    m = o.notna() & s.notna(); o, s = o[m], s[m]
    return 1 - ((s - o) ** 2).sum() / ((o - o.mean()) ** 2).sum() if len(o) > 2 else np.nan

for a, b in zip(sys.argv[1::2], sys.argv[2::2]):
    A, B = series(a), series(b)
    df = pd.DataFrame({"obs": A.obs, "glac": A.sim, "strm": B.sim}).dropna()
    print(f"\n== {a}\n   {b}\n   all: NSE glac {nse(df.obs, df.glac):.3f} strm {nse(df.obs, df.strm):.3f}  mean obs {df.obs.mean():.3f} glac {df.glac.mean():.3f} strm {df.strm.mean():.3f}")
    season = df.index.month.map(lambda m: "DJF" if m in (12, 1, 2) else "MAM" if m < 6 else "JJA" if m < 9 else "SON")
    for k, g in df.groupby(season):
        print(f"   {k}: n {len(g):5d}  mean obs {g.obs.mean():7.3f} glac {g.glac.mean():7.3f} strm {g.strm.mean():7.3f}  SSE glac {((g.glac-g.obs)**2).sum():9.1f} strm {((g.strm-g.obs)**2).sum():9.1f}")
    wy = df.index.year + (df.index.month >= 10)
    for k, g in df.groupby(wy):
        print(f"   WY{k}: n {len(g):3d}  mean glac {g.glac.mean():7.3f} strm {g.strm.mean():7.3f}  SSE glac {((g.glac-g.obs)**2).sum():8.1f} strm {((g.strm-g.obs)**2).sum():8.1f}")
