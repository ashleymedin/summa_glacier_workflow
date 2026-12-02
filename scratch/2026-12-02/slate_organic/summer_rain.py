#!/usr/bin/env python3
"""Summer storms at Slate: gauge discharge peaks against SNOTEL 958 daily precipitation and the forcing's basin rain (mm/d), Jun-Sep."""
import glob, json, os, sys
import netCDF4 as nc, numpy as np, pandas as pd
WF = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
sys.path.insert(0, WF)
from plot_slate_runs import aligned
j = json.load(open(f"{WF}/data/domain_SlateCreek/observations/snotel/coldfoot_958_daily.json"))[0]["data"]
el = next(e for e in j if e["stationElement"]["elementCode"] == "PRCP")
sn = pd.Series({pd.Timestamp(v["date"]): v.get("value", np.nan) for v in el["values"]}) * 25.4
fs = sorted(glob.glob(f"{WF}/runs/slate_stream_kfix/forcing/*.nc"))
parts = []
for f in fs:
    d = nc.Dataset(f)
    t = pd.to_datetime(nc.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False))
    p = np.asarray(d["pptrate"][:]); a = None
    parts.append(pd.Series(p.mean(axis=1) * 3600, index=t))
era = pd.concat(parts).resample("D").sum()
q = aligned("slate_stream_kfix", "mc_kfix_rerun", "160")["discharge"]
for y in sys.argv[1:] or ["2010"]:
    df = pd.DataFrame({"Qobs": q.obs, "Qsim": q.sim, "snotel": sn, "era5": era})[f"{y}-06-01":f"{y}-09-15"]
    print(df.round(1).to_string())
    print(y, "Jun-Sep totals snotel %.0f era5 %.0f mm; days >5 mm snotel %d era5 %d; days >0.5 mm snotel %d era5 %d" % (
        df.snotel.sum(), df.era5.sum(), (df.snotel > 5).sum(), (df.era5 > 5).sum(), (df.snotel > .5).sum(), (df.era5 > .5).sum()))
