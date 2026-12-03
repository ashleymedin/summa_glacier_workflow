#!/usr/bin/env python3
"""Spring break-up per reach: when the model cover goes (ice thickness < 1 cm) against when the gauge leaves 0 C, with the
cover's thickness and snow on 1 Apr, and the reach Q ratio to its winter (Feb-Mar) mean at both dates.

    breakup.py <case>:<rerun>:<sample suffix> [stream hruIds, default 10,11,12] [--plot out.pdf]
"""
import os, sys
import netCDF4 as nc, numpy as np, pandas as pd
WF = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
sys.path.insert(0, WF)
from plot_slate_runs import aligned
args = [a for a in sys.argv[1:] if not a.startswith("--")]
plot = sys.argv[sys.argv.index("--plot") + 1] if "--plot" in sys.argv else None
if plot: args.remove(plot)
case, run, lab = args[0].split(":")
ids = [int(x) for x in args[1].split(",")] if len(args) > 1 else [10, 11, 12]
f = [x for x in os.listdir(f"{WF}/runs/{case}/{run}/sample_{lab}/output") if x.endswith("_day.nc") and "spinup" not in x][0]
d = nc.Dataset(f"{WF}/runs/{case}/{run}/sample_{lab}/output/{f}")
t = pd.DatetimeIndex(pd.to_datetime(nc.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False,
                                                  only_use_python_datetimes=True))).normalize()
H = [list(d["hruId"][:]).index(h) for h in ids]
def dom(v):  # the stream domain's value: largest magnitude over domains
    a = np.asarray(d[v][:]); a = np.where(np.abs(a) > 1e20, np.nan, a)
    return np.nanmax(a, axis=2)[:, H] if a.ndim == 3 else a[:, H]
st = d["domType"][:]
S = {v: pd.DataFrame(dom(v), index=t, columns=ids) for v in ["scalarLakeIceThick_mean", "scalarStreamTemp_mean", "scalarStreamOutflow_mean",
                                                           "scalarStreamDepth_mean"] if v in d.variables}
# snow on the stream domain: pick the stream domain explicitly (domType differs from land)
sw = np.asarray(d["scalarSWE_mean"][:]); sw = np.where(np.abs(sw) > 1e20, np.nan, sw)
stype = np.array([[st[h, k] for k in range(st.shape[1])] for h in H])
ev = aligned(case, run, lab)
g = ev["stream_temperature"].reindex(t)
out = []
for y in sorted(set(t.year)):
    if not ((t.year == y) & (t.month == 4)).any(): continue
    sp = (t >= f"{y}-04-01") & (t <= f"{y}-07-15")
    go = g.obs[sp]; gs = g.sim[sp]
    gopen = go[go > 0.3].index.min()  # gauge leaves 0 C
    sopen = gs[gs > 0.3].index.min()
    row = {"year": y, "gauge>0.3": gopen.strftime("%m-%d") if pd.notna(gopen) else "-",
           "sim>0.3": sopen.strftime("%m-%d") if pd.notna(sopen) else "-"}
    for h in ids:
        ice = S["scalarLakeIceThick_mean"][h][sp]
        gone = ice[ice < 0.01].index.min()
        row[f"ice1Apr_{h}"] = round(float(ice.iloc[0]), 2)
        row[f"iceMax_{h}"] = round(float(S["scalarLakeIceThick_mean"][h][f"{y-1}-10-01":f"{y}-06-30"].max()), 2)
        row[f"gone_{h}"] = gone.strftime("%m-%d") if pd.notna(gone) else "-"
        q = S["scalarStreamOutflow_mean"][h]
        qw = q[f"{y}-02-01":f"{y}-03-31"].mean()
        row[f"Q/Qw@gauge_{h}"] = round(float(q.get(gopen, np.nan) / qw), 1) if pd.notna(gopen) else np.nan
    out.append(row)
print(pd.DataFrame(out).set_index("year").T.to_string())
if plot:
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    with PdfPages(plot) as pdf:
        for y in sorted(set(t.year)):
            sp = (t >= f"{y}-04-01") & (t <= f"{y}-06-30")
            if sp.sum() < 30: continue
            fig, ax = plt.subplots(3, 1, figsize=(8, 8), sharex=True)
            for h in ids:
                ax[0].plot(t[sp], S["scalarLakeIceThick_mean"][h][sp], label=f"ice {h}")
                ax[1].plot(t[sp], S["scalarStreamOutflow_mean"][h][sp], label=f"Q {h}")
                ax[2].plot(t[sp], S["scalarStreamTemp_mean"][h][sp] - 273.15, label=f"T {h}")
            ax[1].plot(t[sp], ev["discharge"].obs.reindex(t)[sp], "k", label="Q gauge")
            ax[2].plot(t[sp], g.obs[sp], "k", label="gauge"); ax[2].plot(t[sp], g.sim[sp], "k--", label="sim")
            ax[0].set_ylabel("ice (m)"); ax[1].set_ylabel("Q (m3/s)"); ax[2].set_ylabel("T (C)")
            for a in ax: a.legend(fontsize=7)
            ax[0].set_title(f"{case} {lab} {y}"); pdf.savefig(fig); plt.close(fig)
