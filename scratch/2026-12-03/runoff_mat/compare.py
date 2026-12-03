"""Before/after the mat runoff on Slate's high tundra HRUs: late-June soil temperatures, runoff exit temperature, and the
September maximum thaw depth (first layer with ice from the top, layer base), mean over water years."""
import sys, numpy as np, xarray as xr
def load(f):
    d = xr.open_dataset(f); return d, list(d.hruId.values.ravel())
(a, ids), (b, _) = load(sys.argv[1]), load(sys.argv[2])
t = a.time.to_index(); late = np.where(((t.month == 6) & (t.day >= 20)) | ((t.month == 7) & (t.day <= 5)))[0]
for h in (3, 6, 9):
    i = ids.index(h)
    print(f"HRU {h}")
    for lab, d in (("before", a), ("after", b)):
        s = d.isel(hru=i, dom=0)
        T = s.mLayerTemp.isel(time=late).mean('time').values[:5] - 273.16
        q = s.scalarSurfaceRunoff_mean.isel(time=late).values
        line = f"  {lab:6s} T0-4 " + " ".join(f"{x:5.1f}" for x in T)
        if 'scalarRunoffMatHeat_mean' in d:
            hm = s.scalarRunoffMatHeat_mean.isel(time=late).values
            line += f"  mat heat {hm.mean():6.2f} W/m2, runoff warms by {hm.sum()/(4.18e6*q.sum()):5.2f} K"
        ice = s.mLayerVolFracIce.values; z = s.mLayerDepth.values
        thaw = []
        for k in range(len(t)):
            if t[k].month == 9 and t[k].day == 15:
                frozen = np.where(ice[k, :13] > 0)[0]; j = frozen[0] if len(frozen) else 13
                thaw.append(z[k, :j].sum())
        line += f"  mid-Sep thaw {np.mean(thaw):.2f} m"
        print(line)
