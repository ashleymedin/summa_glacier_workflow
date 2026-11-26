"""Lemon Creek's rain gradient above Juneau Airport from the 1280 m station (18 Jul - 30 Sep 2026), as correct_forcing_to_station.py's --rain-grad
uses it: rain at an HRU is ERA5 there x the airport's monthly catch ratio x (1 + g (z - 6 m)). So g is fitted so the forcing's rain at 1280 m over the
airport's equals the station's undercatch-corrected catch over the airport's, ERA5's own rise from 6 to 1280 m taken out.
Station catch corrected with its own hourly wind and temperature (shield unknown: SA and UN both shown); the airport's (daily only in 2026) with its
Jul-Sep mean catch efficiency from its hourly years. ERA5's rise: its Jul-Sep rain at 1280 m over 6 m (along_elevation) on the 2005-2025 forcing."""
import glob
import os
import sys

import numpy as np
import pandas as pd
from netCDF4 import Dataset

W = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, W)
import correct_forcing_to_station as c  # noqa: E402

ST = f"{W}/data/domain_LemonCreek/observations/stations"
s = pd.read_csv(f"{ST}/1280/LVL2/lemoncreek1280_hourly_LVL2_2026.csv", parse_dates=["local_time"]).set_index("local_time")
s = s.loc["2026-07-18":"2026-09-30 23:00"].dropna(subset=["Precip_Incremental"])
a = pd.read_csv(os.path.join(os.path.dirname(__file__), "airport_daily_2026.csv"), parse_dates=["DATE"]).set_index("DATE").PRCP.loc["2026-07-18":"2026-09-30"]
days = sorted(set(s.index.normalize()) & set(a.dropna().index))
s, a = s[s.index.normalize().isin(days)], a.loc[days]
u, t = s.WindSpeed.ffill().fillna(s.WindSpeed.mean()).values, s.site_temp.ffill().values

# airport catch efficiency, Jul-Sep of its hourly years
air = c.read_station(f"{ST}/6")
h = sorted(set(air["PR"]) & set(air["U"]) & set(air["T"]))
hr = pd.to_datetime([c.EPOCH + pd.Timedelta(hours=x) for x in h])
js = hr.month.isin([7, 8, 9])
pr, ua, ta = (np.array([air[v][x] for x in h])[js] for v in ("PR", "U", "T"))
eff_air = pr.sum() / (pr / c.catch_efficiency(ua * c.WIND_10M_TO_GAUGE, ta, "SA")).sum()

# ERA5's own Jul-Sep rise from the airport to 1280 m, in the uncorrected forcing
fr = f"{W}/data/domain_LemonCreek_grus/forcing/SUMMA_input"
files = [f for f in sorted(glob.glob(f"{fr}/*.nc")) if any(f"_{y}0{m}" in f or f"{y}0{m}" in os.path.basename(f) for y in range(2005, 2026) for m in (7, 8, 9))]
with Dataset(f"{W}/data/domain_LemonCreek_grus/settings/SUMMA/attributes.nc") as d:
    z_of = dict(zip(np.array(d["hruId"][:]).astype(int), np.array(d["elevation"][:], float)))
tot = None
for f in files:
    with Dataset(f) as d:
        z = np.array([z_of[int(x)] for x in d["hruId"][:]])
        p = np.array(d["pptrate"][:], float).sum(axis=0)
        tot = p if tot is None else tot + p
rise = (c.along_elevation(z, tot[None, :], 1280.0) / c.along_elevation(z, tot[None, :], 6.0))[0]

print(f"{len(days)} days; caught: 1280 m {s.Precip_Incremental.sum():.0f} mm, airport {a.sum():.0f} mm, ratio {s.Precip_Incremental.sum() / a.sum():.2f}")
print(f"airport Jul-Sep catch efficiency {eff_air:.3f} ({js.sum()} h); ERA5 Jul-Sep 1280 m over 6 m {rise:.3f} ({len(files)} files)")
for shield in ("SA", "UN"):
    sc = (s.Precip_Incremental.values / c.catch_efficiency(u, t, shield)).sum()
    r = sc / (a.sum() / eff_air)
    g = (r / rise - 1.0) / (1280.0 - 6.0)
    print(f"{shield}: station catch {s.Precip_Incremental.sum() / sc:.3f}, corrected ratio {r:.2f}, rain multiplier at 1280 m {r / rise:.2f}, gradient {g:.5f} m-1"
          f" (1291 m HRU {1 + g * 1285:.2f}; stakes' 0.00120 gives {1 + 0.0012 * 1285:.2f})")
