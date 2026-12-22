#!/usr/bin/env python3
"""The tributary GRU's water budget with and without the snow cover, mm a year: precipitation and evaporation against runoff and storage change: budget.py <GRU> <run folder> ..."""
import glob, sys
import netCDF4 as n, numpy as np
g = int(sys.argv[1]); Y = 86400 * 365.25
for r in sys.argv[2:]:
    f = lambda k: n.Dataset([x for x in glob.glob(f"runs/{r}/output/*_{k}.nc") if "spinup" not in x][0]); y, t = f("day"), f("timestep"); a = n.Dataset(glob.glob(f"runs/{r}_settings/attributes.nc")[0]); h2g = dict(zip(a["hruId"][:].tolist(), a["hru2gruId"][:].tolist())); hr = [i for i, h in enumerate(np.ma.filled(y["hruId"][:], 0).tolist()) if h2g[int(h)] == g]
    A = np.ma.filled(y["DOMarea_mean"][:, hr].astype(float), 0); A = np.where((A > 0) & (A < 1e10), A, 0); S = A.sum((1, 2)); x = lambda k: float((np.where(A > 0, np.ma.filled(y[k + "_mean"][:, hr].astype(float), 0), 0) * A).sum((1, 2)).__truediv__(S).mean() * Y)
    P, E = x("scalarRainfall") + x("scalarSnowfall"), x("scalarTotalET") + x("scalarGroundSublimation") + x("scalarCanopySublimation"); c = [int(q) for q in np.ma.filled(t["gruId"][:], 0)].index(g); Q = float(np.ma.filled(t["averageRoutedRunoff"][:, c].astype(float), 0).mean() * Y * 1000); D = float(np.ma.filled(t["basin__StorageChange"][:, c].astype(float), 0).mean() * Y); print(f"{r.split('/')[-1]:16s} P {P:.2f} evaporation {E:.2f} runoff {Q:.2f} storage {D:.2f} unclosed {P + E - Q - D:.3f}", "upland snow melted by the stream %.2f" % (x("scalarStreamBankMelt") * 1000))
