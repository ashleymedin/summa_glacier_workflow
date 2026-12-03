#!/usr/bin/env python3
"""Forcing air temperature at SNOTEL 958 (326 m, extrapolated from the two lowest HRUs) against its hourly TOBS:
bias and RMSE by month, before and after correct_forcing_to_station.py --temp-station 326, and by water year."""
import glob, sys
import numpy as np
sys.path.insert(0, ".")
from correct_forcing_to_station import read_station, along_elevation
from netCDF4 import Dataset
from datetime import timedelta
from correct_forcing_to_station import EPOCH

D = "data/domain_SlateCreek"
A = "runs/slate_stream_org_pf/summa_inputs/attributes.nc"
st = read_station(f"{D}/observations/stations/326")["T"]
with Dataset(A) as d:
    elev = dict(zip(d["hruId"][:].tolist(), d["elevation"][:].tolist()))

def series(folder):
    h, t = [], []
    for f in sorted(glob.glob(f"{folder}/*.nc")):
        with Dataset(f) as d:
            z = np.array([elev[int(i)] for i in d["hruId"][:]])
            h.append(np.array(d["time"][:]).astype(int))
            t.append(along_elevation(z, np.array(d["airtemp"][:], float), 326.0) - 273.15)
    return np.concatenate(h), np.concatenate(t)

h, raw = series(f"{D}/forcing/SUMMA_input/wet_days_bettles")
_, cor = series(f"{D}/forcing/SUMMA_input/wet_days_tcoldfoot")
obs = np.array([st.get(x, np.nan) for x in h])
ok = np.isfinite(obs)
dt = [EPOCH + timedelta(hours=int(x)) for x in h]
mon = np.array([t.month for t in dt]); wy = np.array([t.year + (t.month >= 10) for t in dt])
print("month  bias raw  bias cor  rmse raw  rmse cor   (forcing - station, K)")
for m in range(1, 13):
    s = ok & (mon == m)
    print(f"{m:5d}  {np.mean(raw[s]-obs[s]):8.2f}  {np.mean(cor[s]-obs[s]):8.2f}  {np.sqrt(np.mean((raw[s]-obs[s])**2)):8.2f}  {np.sqrt(np.mean((cor[s]-obs[s])**2)):8.2f}")
s = ok
print(f"  all  {np.mean(raw[s]-obs[s]):8.2f}  {np.mean(cor[s]-obs[s]):8.2f}  {np.sqrt(np.mean((raw[s]-obs[s])**2)):8.2f}  {np.sqrt(np.mean((cor[s]-obs[s])**2)):8.2f}")
print("water year: Apr-May bias raw/cor, Jun-Sep bias raw/cor")
for y in range(2005, 2027):
    a = ok & (wy == y) & np.isin(mon, (4, 5)); b = ok & (wy == y) & np.isin(mon, (6, 7, 8, 9))
    print(f"{y}  {np.mean(raw[a]-obs[a]):6.2f} {np.mean(cor[a]-obs[a]):6.2f}   {np.mean(raw[b]-obs[b]):6.2f} {np.mean(cor[b]-obs[b]):6.2f}")
