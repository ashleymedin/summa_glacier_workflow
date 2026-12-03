#!/usr/bin/env python3
"""A case's forcing with SNOTEL 958's air-temperature offsets (wet_days_tcoldfoot/corrections.csv) added in June-September only,
by hour type as correct_forcing_to_station.py does (wet where pptrate > its wet_threshold).

    summer_temp.py <case forcing folder> <corrections.csv> <output folder>
"""
import csv, glob, os, sys
from datetime import datetime, timedelta
import netCDF4 as nc4
import numpy as np

src, corr, out = sys.argv[1:4]
MONTHS = (6, 7, 8, 9)
rows = list(csv.reader(open(corr)))
head = rows[0]
off = {int(r[0]): r for r in rows[1:] if r and r[0].isdigit()}
thr = float(next(r for r in rows if r and r[0] == "wet_threshold_mm_per_h")[1])
os.makedirs(out, exist_ok=True)
for f in sorted(glob.glob(os.path.join(src, "*.nc"))):
    with nc4.Dataset(f) as s, nc4.Dataset(os.path.join(out, os.path.basename(f)), "w") as d:
        d.setncatts({k: s.getncattr(k) for k in s.ncattrs()})
        for name, dim in s.dimensions.items():
            d.createDimension(name, None if dim.isunlimited() else len(dim))
        for name, v in s.variables.items():
            o = d.createVariable(name, v.dtype, v.dimensions, fill_value=getattr(v, "_FillValue", None))
            o.setncatts({k: v.getncattr(k) for k in v.ncattrs() if k != "_FillValue"})
            o[:] = v[:]
        m = np.array([(datetime(1900, 1, 1) + timedelta(hours=int(h))).month for h in s["time"][:]])
        wet = np.asarray(s["pptrate"][:]) * 3600.0 > thr
        t = np.asarray(s["airtemp"][:], float)
        for j, h in enumerate(np.asarray(s["hruId"][:]).astype(int)):
            for mm in MONTHS:
                for typ, sel in (("dry", ~wet[:, j]), ("wet", wet[:, j])):
                    k = sel & (m == mm)
                    t[k, j] += float(off[h][head.index(f"airtemp_offset_{typ}_K_{mm:02d}")])
        d["airtemp"][:] = t
        d.history = getattr(s, "history", "") + "; summer_temp.py: SNOTEL 958 offsets in Jun-Sep"
print(f"written to {out}")
