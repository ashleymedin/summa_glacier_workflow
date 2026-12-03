"""Late-June soil column and surface runoff split on Slate's high tundra HRUs (3, 6, 9), from a rerun's daily output."""
import sys, numpy as np, xarray as xr
d = xr.open_dataset(sys.argv[1])
ids = d.hruId.values.ravel() if d.hruId.ndim else d.hruId.values
print("vars:", [v for v in d.data_vars if v.startswith(('mLayer','scalarSurf','scalarInf'))])
t = d.time.to_index()
sel = (t.month == 6) & (t.day >= 20) | (t.month == 7) & (t.day <= 5)
for h in (3, 6, 9):
    i = int(np.where(ids == h)[0][0]) if h in ids else None
    if i is None: continue
    sub = d.isel(hru=i, dom=0, time=np.where(sel)[0]) if 'dom' in d.mLayerTemp.dims else d.isel(hru=i, time=np.where(sel)[0])
    f = lambda v: float(sub[v + '_mean'].mean()) * 86400e3
    print(f"HRU {h}: SR {f('scalarSurfaceRunoff'):.2f} IE {f('scalarSurfaceRunoff_IE'):.2f} SE {f('scalarSurfaceRunoff_SE'):.2f} "
          f"inf {f('scalarInfiltration'):.2f} R+M {f('scalarRainPlusMelt'):.2f} mm/d  Twb {float(sub.scalarTwetbulb_mean.mean())-273.16:.1f} C")
    T = sub.mLayerTemp.mean('time').values - 273.16; L = sub.mLayerVolFracLiq.mean('time').values
    I = sub.mLayerVolFracIce.mean('time').values; z = sub.mLayerDepth.mean('time').values
    for k in range(len(T)):
        if np.isfinite(T[k]) and abs(T[k]) < 1e3: print(f"   {k:2d} dz {z[k]:.3f} T {T[k]:6.2f} liq {L[k]:.3f} ice {I[k]:.3f}")
