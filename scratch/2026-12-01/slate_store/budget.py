"""Slate trial budget: monthly upland water terms and the mid-August soil profile of each upland HRU.
python budget.py [run folder] (default trial 136 budget rerun)"""
import sys, glob
import numpy as np, xarray as xr
run = sys.argv[1] if len(sys.argv) > 1 else "runs/slate_stream_short/mc_added_full_rerun/sample_136_budget"
d = xr.open_dataset(glob.glob(f"{run}/output/*rank*_sample*_day.nc")[0]).isel(dom=0)
area = d.DOMarea_mean.isel(time=0).values
up = np.where(area > 0)[0]; d = d.isel(hru=up); w = xr.DataArray(area[up] / area[up].sum(), dims="hru")
day = 86400e3  # m s-1 to mm d-1
terms = {"rain": "scalarRainfall", "snow": "scalarSnowfall", "ET": "scalarTotalET", "surf": "scalarSurfaceRunoff",
         "lat": "scalarSoilBaseflow", "drain": "scalarSoilDrainage"}
rows = {k: (d[v + "_mean"] * w).sum("hru") * {"rain": 86400, "snow": 86400, "ET": -86400}.get(k, day)
        for k, v in terms.items()}  # kg m-2 s-1 or m s-1 to mm d-1, ET positive up
rows["liq"] = (d.scalarTotalSoilLiq_mean * w).sum("hru"); rows["ice"] = (d.scalarTotalSoilIce_mean * w).sum("hru")
df = xr.Dataset(rows).to_dataframe()
print("upland monthly means: fluxes mm/d, soil liquid and ice kg m-2")
print(df.groupby(df.index.month).mean().round(2).to_string())
sel = (d.time.dt.month == 8) & (d.time.dt.day == 15)
print("\nAug 15 soil profile, mean over years (layers 2.5, 10, 25, 50 cm, 1, 1.5, 2.5, 4, 6, 9, 13, 20, 30 m bottoms)")
for i, h in enumerate(up):
    p = d.isel(hru=i)[["mLayerTemp", "mLayerVolFracLiq", "mLayerVolFracIce"]].sel(time=sel).mean("time").isel(midToto=slice(0, 13))
    lf = d.scalarSoilBaseflow_mean.isel(hru=i).sel(time=d.time.dt.month.isin([8, 9])).mean().item() * day
    print(f"hru {h+1}  Aug-Sep lateral {lf:.2f} mm/d\n   T  " + " ".join(f"{t-273.15:5.1f}" for t in p.mLayerTemp.values))
    print("  liq " + " ".join(f"{x:5.2f}" for x in p.mLayerVolFracLiq.values) +
          "\n  ice " + " ".join(f"{x:5.2f}" for x in p.mLayerVolFracIce.values))
