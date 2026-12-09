#!/usr/bin/env python3
"""A stage-1 case's pick for stage 2: the most balanced trial of its merged seed fronts whose autumn low flow is within
--max-ratio of the gauge's (model / gauge on the lower half of the gauge's 15 Sep - 30 Nov days, WY2006 on).

The --top most balanced trials (pick4.py's distance: each objective scaled by its span on the merged front) are rerun with daily
output (rerun_trials.py, label "pick"), most balanced first, and the first that passes is taken; if none passes, the one with the
lowest ratio, flagged. Writes picks/<case>.json.

    pick.py CASE NAME [NAME ...] --obs data/domain_Wolverine/observations/calibration/USGS_15236900_daily_flow.nc
"""
import argparse, glob, json, os, subprocess, sys
import netCDF4 as nc, numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.abspath(os.path.join(HERE, "../../../runs"))
GLACIER = os.path.dirname(RUNS)


def when(ds):
    return pd.to_datetime(nc.num2date(ds["time"][:], ds["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True))


def merged_front(case, names):
    rows = []
    for n in names:
        with nc.Dataset(glob.glob(os.path.join(RUNS, case, n, "output", "*_calibration.nc"))[0]) as d:
            o = np.ma.filled(d["objective"][:].astype(float), np.nan)
            sense = [s.strip() for s in d["objective"].sense.split(",")]
            targets = [s.strip() for s in d["objective"].target.split(",")]
        rows += [(n, i + 1, o[i]) for i in range(len(o)) if np.isfinite(o[i]).all()]
    o = np.array([r[2] for r in rows])
    loss = np.column_stack([-o[:, k] if s == "maximize" else o[:, k] for k, s in enumerate(sense)])
    front = [i for i in range(len(rows)) if not any((loss[j] <= loss[i]).all() and (loss[j] < loss[i]).any() for j in range(len(rows)))]
    f = loss[front]
    span = np.where(np.ptp(f, 0) > 0, np.ptp(f, 0), 1.0)
    dist = np.linalg.norm((f - f.min(0)) / span, axis=1)
    return [rows[front[k]] for k in np.argsort(dist)], targets


def autumn_ratio(run, obs, reach):
    """Model / gauge mean flow on the lower half of the gauge's 15 Sep - 30 Nov days from WY2006."""
    with nc.Dataset(obs) as o:
        ob = pd.Series(np.ma.filled(o["q_obs"][:].astype(float), np.nan).ravel(),
                       index=when(o).normalize() - pd.Timedelta("1D")).groupby(level=0).mean()
    ts = nc.Dataset(glob.glob(f"{run}/output/*sample000001_timestep.nc")[0])
    if "Q_reach" in ts.variables:  # routed: mizuRoute's discharge at the gauge reach
        with nc.Dataset(os.path.join(run + "_settings", "..", "..", "topology.nc")) as t:
            seg = list(np.asarray(t["segId"][:]))
        q = pd.Series(np.ma.filled(ts["Q_reach"][:, seg.index(reach), 0], np.nan), index=when(ts)).resample("D").mean()
    else:
        with nc.Dataset(os.path.join(run + "_settings", "attributes.nc")) as at:
            hg, ha = np.asarray(at["hru2gruId"][:]), np.asarray(at["HRUarea"][:], float)
            w = np.array([ha[hg == g].sum() for g in np.asarray(at["gruId"][:])])
        r = np.ma.filled(ts["averageRoutedRunoff"][:], np.nan).reshape(len(ts["time"]), -1)
        q = pd.Series((r * w).sum(axis=1), index=when(ts)).resample("D").mean()
    df = pd.DataFrame({"obs": ob, "model": q}).dropna()
    df = df[df.index >= "2005-10-01"]
    a = df[((df.index.month == 9) & (df.index.day >= 15)) | df.index.month.isin([10, 11])]
    low = a[a.obs <= a.obs.median()]
    return float(low.model.mean() / low.obs.mean())


def main():
    p = argparse.ArgumentParser()
    p.add_argument("case")
    p.add_argument("names", nargs="+")
    p.add_argument("--obs", required=True, help="the gauge's full daily flow file, relative to the workflow")
    p.add_argument("--reach", type=int, default=1, help="gauge reach id on a routed case")
    p.add_argument("--top", type=int, default=6)
    p.add_argument("--max-ratio", type=float, default=1.5)
    p.add_argument("--jobs", type=int, default=3)
    a = p.parse_args()
    ranked, targets = merged_front(a.case, a.names)
    top = ranked[:a.top]
    for n in a.names:  # rerun the ones not yet rerun, one call per seed
        todo = [s for m, s, _ in top if m == n and not glob.glob(os.path.join(RUNS, a.case, f"{n}_rerun", f"sample_{s}_pick", "output", "*timestep.nc"))]
        if todo:
            subprocess.run([sys.executable, "rerun_trials.py", a.case, n, *map(str, todo), "--label", "pick", "--jobs", str(a.jobs),
                            "--ranks", "2"], cwd=RUNS, check=True)
    rows = []
    for rank, (n, s, o) in enumerate(top):
        ratio = autumn_ratio(os.path.join(RUNS, a.case, f"{n}_rerun", f"sample_{s}_pick"), os.path.join(GLACIER, a.obs), a.reach)
        rows.append({"rank": rank, "name": n, "sample": s, "autumn_ratio": round(ratio, 3),
                     "objectives": dict(zip(targets, [round(float(x), 4) for x in o]))})
        print(f"{a.case} {n}:{s} rank {rank} autumn x{ratio:.2f}", " ".join(f"{t} {x:.3f}" for t, x in zip(targets, o)), flush=True)
    passing = [r for r in rows if r["autumn_ratio"] <= a.max_ratio]
    pick = passing[0] if passing else min(rows, key=lambda r: r["autumn_ratio"])
    out = {"case": a.case, "pick": pick, "passed": bool(passing), "max_ratio": a.max_ratio, "candidates": rows}
    os.makedirs(os.path.join(HERE, "picks"), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, "picks", f"{a.case}.json"), "w"), indent=1)
    print(f"{a.case}: pick {pick['name']}:{pick['sample']} autumn x{pick['autumn_ratio']}" + ("" if passing else f" (none within x{a.max_ratio})"))


if __name__ == "__main__":
    main()
