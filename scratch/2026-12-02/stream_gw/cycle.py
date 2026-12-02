"""Monthly means over the gauged days of the gauge temperature and each stream run's, and each wetland's and reach's water temperature
and outflow, to see where a run's heat is gained. Usage: cycle.py basin case rerun label [label ...]"""
import sys, os, glob
import numpy as np, pandas as pd, xarray as xr
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../.."))
import plot_setup_runs as P
basin, case, rerun, labels = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
folder, _ = P.OBS[basin]
to = P.series(os.path.join(P.WORKFLOW, folder, P.TEMP[basin]), "t_obs").dropna()
to = (to - 273.15 if to.max() > 200 else to).resample("D").mean().dropna()
to.index = to.index.astype("datetime64[ns]")
rows = {"gauge": to}
for lab in labels:
    rows[lab] = P.reach_temperature(case, rerun, lab).reindex(to.index)
m = pd.DataFrame(rows).groupby(to.index.month).mean()
print(f"{basin} {case}: monthly mean water temperature (C) over gauged days, RMSE (K) over all"); print(m.round(2).to_string())
print("RMSE", {lab: round(float(np.sqrt(((rows[lab] - to) ** 2).mean())), 3) for lab in labels})
for lab in labels:
    d = xr.open_dataset(glob.glob(os.path.join(P.WORKFLOW, "runs", case, rerun, f"sample_{lab}", "output", "*rank0001_sample*_day.nc"))[0])
    typ = d["domType"].values
    out = {}
    for h, k in zip(*np.where((typ == 5) | (typ == 6))):
        name = f"h{h + 1}{'wet' if typ[h, k] == 5 else 'rch'}{k + 1}"
        t = d["scalarStreamTemp_mean"].isel(hru=h, dom=k).to_series() - 273.15
        t.index = pd.to_datetime(t.index).round("D")
        out[name + "_T"] = t.reindex(to.index)
        q = d["scalarStreamOutflow_mean"].isel(hru=h, dom=k).to_series(); q.index = t.index
        out[name + "_Q"] = q.reindex(to.index)
    print(f"\n{lab}: each wetland/reach water temperature (C) and outflow (m3/s), monthly over gauged days")
    print(pd.DataFrame(out).groupby(to.index.month).mean().round(2).to_string())
