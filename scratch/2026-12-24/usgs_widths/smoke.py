"""One routed year (the first of the forcing's water years) of a stream case at its defaults, in a short scratch folder; prints exit, flow, temperature at the outlet: smoke.py <case>"""
import glob, os, re, shutil, subprocess, sys, tempfile
W = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + "/../../.."); sys.path.insert(0, W + "/runs"); os.chdir(W + "/runs")
import numpy as np, netCDF4 as nc
from calibrate import HERE, SUMMA_DIR, config_text
c = sys.argv[1]; R = f"{HERE}/{c}"; T = tempfile.mkdtemp(prefix="sm_", dir=sys.argv[2])
os.makedirs(T + "/output"); os.makedirs(T + "/state"); shutil.copy(R + "/summa_inputs/coldState.nc", T + "/state/coldState.nc")
s = config_text(c, R, R + "/summa_inputs", T, "2005-10-01", "2006-09-30", "2005-10-01", "2006-09-30", "dds", 1, 1, temperature=True).replace("write_timeseries = false", "write_timeseries = true").replace("write_Qreach = false", "write_Qreach = true")
open(T + "/config.toml", "w").write(s[:s.index("\n[calibration]")])
r = subprocess.run([f"{SUMMA_DIR}/bin/summa_sundials_mizuroute.exe", "-c", T + "/config.toml", "-r", "e"], cwd=T, stdout=open(T + "/log", "w"), stderr=subprocess.STDOUT).returncode
out = f"{c}: exit {r}"
for f in glob.glob(T + "/output/*.nc"):
    d = nc.Dataset(f)
    if "T_reach" in d.variables:
        t, q = np.ma.filled(d["T_reach"][:].astype(float), np.nan) - 273.15, np.ma.filled(d["Q_reach"][:].astype(float), np.nan); q = q[:, :, 0] if q.ndim == 3 else q; g = int(np.nanmean(q, 0).argmax())
        out += f"; {len(t)} steps, outlet mean flow {np.nanmean(q[:, g]):.2f} m3/s, T {np.nanmin(t[:, g]):.2f} to {np.nanmax(t[:, g]):.2f} C, blank {int(np.isnan(t).sum())}"
print(out, T if r else "")
