#!/usr/bin/env python3
"""Slate's hillslope water by half-month and land HRU, mean over 2006-2011: snowpack outflow, rain, surface runoff, soil
lateral flow, drainage to the aquifer and aquifer baseflow (mm/d), the basin total of each (m3/s), and the soil's thaw.

    sources.py <case>:<rerun>:<sample suffix>
"""
import os, sys
import netCDF4 as nc, numpy as np, pandas as pd
WF = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
sys.path.insert(0, WF)
from plot_slate_runs import aligned
LAND = [1, 2, 3, 4, 5, 6, 7, 8, 9]
HM = ["05a", "05b", "06a", "06b", "07a", "07b", "08a"]
case, run, lab = sys.argv[1].split(":")
d = nc.Dataset(f"{WF}/runs/{case}/{run}/sample_{lab}/output/{case}_rank0001_sample000001_day.nc")
t = pd.DatetimeIndex(pd.to_datetime(nc.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False,
                                                only_use_python_datetimes=True))).normalize()
ids = list(d["hruId"][:])
ix = [ids.index(h) for h in LAND]
att = nc.Dataset(f"{WF}/runs/{case}/{run}/sample_{lab}_settings/attributes.nc")
area = dict(zip(list(att["hruId"][:]), att["HRUarea"][:]))
A = np.array([area[h] for h in LAND])
keep = (t.year >= 2006) & (t.year <= 2011)
hm = np.array([f"{i.month:02d}{'a' if i.day <= 15 else 'b'}" for i in t])


def land(v):  # (time, land HRU), the land domain
    a = np.ma.filled(d[v + "_mean"][:].astype(float), np.nan)
    a = a.reshape(len(t), a.shape[1], -1)[:, :, 0]
    return np.where(np.abs(a) > 1e20, np.nan, a)[:, ix]


MMD = 86400e3
src = {"snowOut": land("scalarSnowDrainage") * MMD, "rain": land("scalarThroughfallRain") * 86400 + land("scalarCanopyLiqDrainage") * 86400,
       "surf": land("scalarSurfaceRunoff") * MMD, "soilLat": land("scalarSoilBaseflow") * MMD,
       "drain": land("scalarSoilDrainage") * MMD, "aqRech": land("scalarAquiferRecharge") * MMD,
       "aqBase": land("scalarAquiferBaseflow") * MMD, "SWE": land("scalarSWE")}

rows = []
for k, a in src.items():
    for h in HM:
        m = keep & (hm == h)
        row = {"var": k, "hm": h}
        row.update({f"H{hh}": np.nanmean(a[m, j]) for j, hh in enumerate(LAND)})
        if k != "SWE":
            row["basin_m3s"] = np.nansum(np.nanmean(a[m], axis=0) * A) / MMD
        rows.append(row)
df = pd.DataFrame(rows).set_index(["var", "hm"])
pd.set_option("display.width", 200)
print("mm/d per land HRU (SWE in mm); basin total in m3/s\n")
print(df.round(2).to_string())

q = aligned(case, run, lab)["discharge"]
q.index = pd.DatetimeIndex(q.index).normalize()
q = q.reindex(t)
print("\nGauge vs model, m3/s:", {h: (round(q.obs[keep & (hm == h)].mean(), 2), round(q.sim[keep & (hm == h)].mean(), 2)) for h in HM})

# the soil column: thaw depth (top of the first frozen soil layer), liquid water above it, and all soil water (mm)
NSOIL, NROCK = 8, 5
lay = {v: np.ma.filled(d[v][:, :, ix, 0].astype(float), np.nan) for v in ("mLayerVolFracIce", "mLayerVolFracLiq", "mLayerDepth")}
nv = (lay["mLayerDepth"] > -1).sum(axis=1)  # (time, hru) valid layers; soil is the last NSOIL+NROCK, rock last
th = {k: np.zeros((len(t), len(LAND))) for k in ("thaw", "liqAbove", "soilLiq", "soilIce")}
for i in range(len(t)):
    for j in range(len(LAND)):
        s0 = nv[i, j] - NSOIL - NROCK
        z, ice, liq = (lay[v][i, s0:s0 + NSOIL, j] for v in ("mLayerDepth", "mLayerVolFracIce", "mLayerVolFracLiq"))
        fz = np.nonzero(ice > 0.01)[0]
        k = fz[0] if len(fz) else NSOIL
        th["thaw"][i, j] = z[:k].sum(); th["liqAbove"][i, j] = 1e3 * (z[:k] * liq[:k]).sum()
        th["soilLiq"][i, j] = 1e3 * (z * liq).sum(); th["soilIce"][i, j] = 1e3 * (z * ice).sum() * 0.917
rows = []
for k, a in th.items():
    for h in HM:
        m = keep & (hm == h)
        row = {"var": k, "hm": h}; row.update({f"H{hh}": np.nanmean(a[m, j]) for j, hh in enumerate(LAND)}); rows.append(row)
print("\nThaw depth (m) and soil water (mm) per land HRU")
print(pd.DataFrame(rows).set_index(["var", "hm"]).round(2).to_string())
