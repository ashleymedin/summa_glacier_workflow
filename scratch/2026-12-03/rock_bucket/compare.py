"""Gauge against each build's reach temperature for the four stream trials: RMSE, monthly means over gauged days, the
day-to-day change in spring (Apr-Jun, its standard deviation and days jumping over 1 K), and the bucket's monthly temperature.
Usage: compare.py label [label ...]"""
import sys, os, glob
import numpy as np, pandas as pd, xarray as xr
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../.."))
import plot_setup_runs as P
CASES = [("wolverine", "wolverine_stream_delta", "calibration_final_rerun", 420), ("wolverine", "wolverine_general_stream", "calibration_s43_rerun", 454),
         ("gulkana", "gulkana_stream", "calibration_final_rerun", 440), ("gulkana", "gulkana_general_stream", "calibration_s43_rerun", 465)]
labels = sys.argv[1:]
for basin, case, rerun, n in CASES:
    folder, _ = P.OBS[basin]
    to = P.series(os.path.join(P.WORKFLOW, folder, P.TEMP[basin]), "t_obs").dropna()
    to = (to - 273.15 if to.max() > 200 else to).resample("D").mean().dropna()
    to.index = to.index.astype("datetime64[ns]")
    rows = {"gauge": to}
    for lab in labels:
        try: rows[lab] = P.reach_temperature(case, rerun, f"{n}_{lab}").reindex(to.index)
        except Exception as e: print(case, lab, "missing", e)
    df = pd.DataFrame(rows)
    print(f"\n=== {case} {n}: monthly mean (C) over gauged days")
    print(df.groupby(df.index.month).mean().round(2).to_string())
    spring = df[df.index.month.isin([4, 5, 6])].diff()
    spring = spring[spring.index.to_series().diff().dt.days == 1]
    for c in df.columns:
        r = "" if c == "gauge" else f"RMSE {np.sqrt(((df[c] - df['gauge'])**2).mean()):.3f}  "
        print(f"  {c:6s} {r}spring dT sd {spring[c].std():.3f}  jumps>1K {int((spring[c].abs() > 1).sum())}")
    aq = {}
    for lab in labels:
        f = glob.glob(os.path.join(P.WORKFLOW, "runs", case, rerun, f"sample_{n}_{lab}", "output", "*rank0001_sample*_day.nc"))
        if not f: continue
        d = xr.open_dataset(f[0])
        if "scalarAquiferTemp_mean" not in d: continue
        typ = d["domType"].values
        for h, k in zip(*np.where(typ > 0)):
            t = d["scalarAquiferTemp_mean"].isel(hru=h, dom=k).to_series() - 273.15
            t.index = pd.to_datetime(t.index)
            aq[f"{lab} h{h+1}d{k+1}t{typ[h,k]}"] = t.groupby(t.index.month).mean()
    if aq: print("  bucket temperature per domain, monthly (C)"); print(pd.DataFrame(aq).round(2).T.to_string())
