#!/usr/bin/env python3
"""A SUMMA state without its bedrock layers: each column's nBedrock deepest layers are cut, nSoil shortened and nBedrock
set to 0, so a spun-up bedrockLyrs state can start a run under another deep thermal option.

    strip_bedrock.py <state in> <state out>
"""
import shutil
import sys

import netCDF4 as nc4
import numpy as np

src, dst = sys.argv[1:3]
shutil.copy(src, dst)
with nc4.Dataset(dst, "r+") as d:
    d.set_auto_mask(False)
    nb, ns = d["nBedrock"][:], d["nSoil"][:]
    ntot = d["nSnow"][:] + d["nLake"][:] + d["nGlce"][:] + ns
    fill = {v: d[v]._FillValue if "_FillValue" in d[v].ncattrs() else 9.969209968386869e36 for v in d.variables}
    for h, k in zip(*np.nonzero(nb > 0)):
        b, t, s = int(nb[h, k]), int(ntot[h, k]), int(ns[h, k])
        for v in d.variables:
            dims = d[v].dimensions
            if dims[0] == "midToto":
                d[v][t - b:t, h, k] = fill[v]
            elif dims[0] == "ifcToto":
                d[v][t - b + 1:t + 1, h, k] = fill[v]
            elif dims[0] == "midSoil":
                d[v][s - b:s, h, k] = fill[v]
        d["nSoil"][h, k] = s - b
        d["nBedrock"][h, k] = 0
    print("columns stripped:", int((nb > 0).sum()), "nSoil now", sorted(set(d["nSoil"][:][nb > 0].tolist())))
