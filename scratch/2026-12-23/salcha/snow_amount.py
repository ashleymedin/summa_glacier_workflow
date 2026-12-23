#!/usr/bin/env python3
"""Basin snow of a salcha_general_valley rerun against SWEML and SNOTEL: yearly peak and mean April 1 / May 1 amounts, mm; and April flow and ice at the gauge reach.  snow_amount.py RERUN_FOLDER [...]"""
import glob, json, sys
import numpy as np, pandas as pd, xarray as xr
a = xr.open_dataset("runs/salcha_general_valley/summa_inputs/attributes.nc"); w = a.HRUarea.values / a.HRUarea.values.sum()
o = xr.open_dataset("data/domain_SalchaValley/observations/calibration/salcha_sweml_swe.nc"); s = o.swe_obs.to_series(); s.index = pd.to_datetime(s.index).normalize()
print("SWEML units", o.swe_obs.attrs.get("units"), "n", s.notna().sum(), s.index.min().date(), s.index.max().date())
cols = {"sweml": s}
for run in sys.argv[1:]:
    d = xr.open_dataset([g for g in glob.glob(f"{run}/output/*_day.nc") if "spinup" not in g][0]); t = (pd.to_datetime(d.time.values) - pd.Timedelta(hours=12)).normalize()
    cols[run.split("sample_")[-1]] = pd.Series((d.scalarSWE_mean.values[:, :, 0] * w).sum(1), t)
    sf = pd.Series((d.scalarSnowfall_mean.values[:, :, 0] * w).sum(1) * 86400, t)["2005-10":"2015-09"]
    print(run.split("sample_")[-1], "snowfall after multiplier, mm/yr", round(sf.sum() / 10), "melt+rain runoff ratio data: rain", round(pd.Series((d.scalarRainfall_mean.values[:, :, 0] * w).sum(1) * 86400, t)["2005-10":"2015-09"].sum() / 10))
for f in sorted(glob.glob("data/domain_SalchaValley/observations/stations/*SNTL.json")):
    j = json.load(open(f)); j = j[0] if isinstance(j, list) else j
    for e in j.get("data", []):
        c = e["stationElement"]["elementCode"]
        if c == "WTEQ":
            v = pd.Series({pd.Timestamp(x["date"]): x.get("value") for x in e["values"]}, dtype=float); u = e["stationElement"].get("storedUnitCode")
            cols[f.split("nrcs_")[1][:3] + f"({u})"] = v * (25.4 if u == "in" else 1)
        elif c == "PREC": print(f, c, "present")
df = pd.DataFrame(cols)["2005-10":"2015-09"]; wy = df.index.year + (df.index.month > 9)
print("yearly peak\n", df.groupby(wy).max().round(0).to_string()); print("mean peak", df.groupby(wy).max().mean().round(0).to_dict())
for m, dd in ((4, 1), (5, 1), (5, 15)):
    print(f"{dd}/{m}", df[(df.index.month == m) & (df.index.day == dd)].mean().round(0).to_dict())
