#!/usr/bin/env python3
"""Is the spin-up year (WY2005) like the others at Slate? Air temperature, October-April and May-September precipitation by water year in the added and general forcing, Coldfoot SNOTEL peak SWE and soil: years.py"""
import glob, json, os, numpy as np, pandas as pd, xarray as xr
os.chdir(__file__.rsplit("/scratch/", 1)[0])
for c in ("slate_added_stream", "slate_general_stream"):
    i = f"runs/{c}/summa_inputs"; fl = [l.split()[0].strip("'\"") for l in open(f"{i}/forcingFileList.txt") if l.strip() and l[0] != "!"]
    d0 = os.path.realpath(f"runs/{c}/forcing"); print("\n==", c, d0, len(fl), fl[0])
    a = xr.open_dataset(f"{i}/attributes.nc"); w = a.HRUarea.values; R = []
    for f in fl:
        p = glob.glob(f"{d0}/**/{os.path.basename(f)}", recursive=True)
        if not p: continue
        d = xr.open_dataset(p[0]); R.append(pd.DataFrame({"T": d.airtemp.mean("time").values @ w / w.sum() - 273.16, "P": d.pptrate.mean("time").values @ w / w.sum() * 86400, "n": len(d.time) / 24}, [pd.Timestamp(d.time.values[len(d.time) // 2])]))
    m = pd.concat(R).sort_index(); wy = m.index.year + (m.index.month > 9); cold = (m.index.month > 9) | (m.index.month < 5)
    o = pd.DataFrame({"T": (m["T"] * m.n).groupby(wy).sum() / m.n.groupby(wy).sum(), "T Oct-Apr": m["T"][cold].groupby(wy[cold]).mean(), "T May-Sep": m["T"][~cold].groupby(wy[~cold]).mean(), "P Oct-Apr": (m.P * m.n)[cold].groupby(wy[cold]).sum(), "P May-Sep": (m.P * m.n)[~cold].groupby(wy[~cold]).sum()})
    print(o.round(1).to_string()); print("mean", o.loc[2006:2025].mean().round(1).to_dict())
j = json.load(open("data/domain_SlateCreek/observations/snotel/coldfoot_958_daily.json")); j = j if isinstance(j, list) else [j]; o = {}
for e in j[0]["data"]:
    k = e["stationElement"]; v = pd.Series({pd.Timestamp(x["date"]): x.get("value") for x in e["values"]}, dtype=float)
    if k["elementCode"] == "STO": v = (v - 32) / 1.8; o[f"soil{k['heightDepth']}"] = v.where(v.abs() < 45)
    elif k["elementCode"] == "WTEQ": o["swe"] = v * 25.4
    elif k["elementCode"] in ("TAVG", "TOBS"): o[k["elementCode"]] = (v - 32) / 1.8
o = pd.DataFrame(o); wy = o.index.year + (o.index.month > 9); g = o.groupby(wy); r = g.mean().where(g.count() > 330); r["peak SWE"] = o.swe.groupby(wy).max(); print("\nCOLDFOOT", r.drop(columns="swe").round(1).to_string())
