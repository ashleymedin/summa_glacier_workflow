#!/usr/bin/env python3
"""mHeight of each mixed-tundra (class 19) HRU in the given summa_inputs' attributes.nc set to its canopy top + 1.5 m, as upland_domain.py would."""
import os
import sys

import netCDF4 as nc4

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../..")))
from upland_domain import MHEIGHT_ABOVE

top = float(sys.argv[1])
for inputs in sys.argv[2:]:
    with nc4.Dataset(os.path.join(inputs, "attributes.nc"), "a") as d:
        v = d["vegTypeIndex"][:]
        m = d["mHeight"][:]
        m[v == 19] = top + MHEIGHT_ABOVE
        d["mHeight"][:] = m
        print(inputs, list(d["mHeight"][:]))
