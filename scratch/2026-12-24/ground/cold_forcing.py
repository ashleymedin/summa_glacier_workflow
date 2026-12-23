#!/usr/bin/env python3
"""Copy of Salcha's forcing with air 1.4 K colder, relative humidity and sky emissivity kept, for quad.sh (235 MB; delete after use)."""
import glob, os, shutil
import netCDF4 as nc
import numpy as np
OUT = "runs/salcha_general_valley/forcing_cold14/"
os.makedirs(OUT, exist_ok=True)
es = lambda T: 611.2 * np.exp(17.67 * (T - 273.16) / (T - 29.66))
for f in glob.glob("data/domain_SalchaValley/forcing/SUMMA_input/*.nc"):
    g = shutil.copy(f, OUT + os.path.basename(f))
    with nc.Dataset(g, "a") as d:
        T = d["airtemp"][:]
        d["LWRadAtm"][:] = d["LWRadAtm"][:] * ((T - 1.4) / T) ** 4
        d["spechum"][:] = d["spechum"][:] * es(T - 1.4) / es(T)
        d["airtemp"][:] = T - 1.4
