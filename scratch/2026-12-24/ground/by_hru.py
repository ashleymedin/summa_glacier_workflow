#!/usr/bin/env python3
"""3 m temperature by land type through a Salcha rerun, against ESA CCI's 2 m temperature and permafrost share: by_hru.py RUN_FOLDER [...]"""
import glob, sys
import numpy as np, pandas as pd, xarray as xr
a = xr.open_dataset("runs/salcha_general_valley/summa_inputs/attributes.nc"); A = a.HRUarea.values; veg = a.vegTypeIndex.values; z = a.elevation.values
c = pd.read_csv("data/domain_SalchaValley/attributes/permafrost/hru_permafrost.csv").set_index("hru").loc[a.hruId.values]
kind = np.where(veg == 19, np.where(z > 1000, "alpine tundra", "low tundra"), np.where(z > 600, "forest >600 m", "forest <600 m"))
base = pd.DataFrame({"km2": pd.Series(A / 1e6).groupby(kind).sum().round()})
mean = lambda v: pd.Series({k: np.average(v[kind == k], weights=A[kind == k]) for k in base.index})
base["CCI GST"], base["CCI T2m"], base["CCI T5m"], base["CCI PF %"] = mean(c.GST.values), mean(c.T2m.values), mean(c.T5m.values), mean(c.PFR.values)
print(base.round(1).to_string())
for run in sys.argv[1:]:
    d = xr.open_dataset([x for x in glob.glob(f"{run}/output/*_day.nc") if "spinup" not in x][0]); t = pd.to_datetime(d.time.values)
    T = d.mLayerTemp.values[..., 0]; ok = (T > 200) & (T < 340); n = ok.sum(1); I, J = np.indices(n.shape)
    s0 = n - n.min(0); top, bot = T[I, s0, J] - 273.16, T[I, s0 + 7, J] - 273.16  # any bedrock layers lie below the eight soil layers; swe = d.scalarSWE_mean.values[:, :, 0]; ice = d.scalarTotalSoilIce_mean.values[:, :, 0]; dep = None
    wy = t.year + (t.month > 9); yr = lambda x: np.stack([x[wy == y].mean(0) for y in range(2006, 2016)])
    pk = np.stack([swe[wy == y].max(0) for y in range(2006, 2016)]).mean(0); m = lambda months, x: x[np.isin(t.month, months)].mean(0)
    r = pd.DataFrame({"peak SWE": mean(pk), "top yr": mean(yr(top).mean(0)), "top DJF": mean(m([12, 1, 2], top)), "top JJA": mean(m([6, 7, 8], top)), "3m 2006": mean(yr(bot)[0]), "3m 2010": mean(yr(bot)[4]), "3m 2015": mean(yr(bot)[9]),
                      "ice Sep06": mean(ice[(t.year == 2006) & (t.month == 9)].mean(0)), "ice Sep15": mean(ice[(t.year == 2015) & (t.month == 9)].mean(0))})
    print("\n" + run.split("sample_")[-1]); print(r.round(1).to_string())
