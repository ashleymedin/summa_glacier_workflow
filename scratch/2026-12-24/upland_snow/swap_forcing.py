#!/usr/bin/env python3
"""Gulkana's added-data forcing for Oct 2004 - Sep 2015 with the wind, or all weather but precipitation, of the general setup: swap_forcing.py <out>/{wind,met}"""
import glob, os, shutil, sys, netCDF4 as nc
A, G = "data/domain_Gulkana/forcing/SUMMA_input/station_corrected/", "data/domain_Gulkana_general/forcing/SUMMA_input/"
for how, names in (("wind", ["windspd"]), ("met", ["windspd", "airtemp", "spechum", "SWRadAtm", "LWRadAtm", "airpres"])):
    o = os.path.join(sys.argv[1], how); os.makedirs(o, exist_ok=True)
    gen = {f[-9:-3]: f for f in glob.glob(G + "*.nc")}
    for f in glob.glob(A + "*.nc"):
        m = f[-9:-3]
        if not "200410" <= m <= "201509": os.symlink(os.path.abspath(f), os.path.join(o, os.path.basename(f))); continue
        p = shutil.copy(f, o)
        with nc.Dataset(p, "a") as d, nc.Dataset(gen[m]) as g:
            assert (d["hruId"][:] == g["hruId"][:]).all() and d["pptrate"].shape == g["pptrate"].shape
            for k in names: d[k][:] = g[k][:]
