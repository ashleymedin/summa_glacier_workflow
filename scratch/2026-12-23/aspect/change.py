"""Mean summer glacier melt, land peak SWE and yearly minimum SWE growth, and glacier area at the end, slope against height2."""
import glob, warnings; warnings.filterwarnings("ignore")
import netCDF4 as n, numpy as np
R = ["wolverine_added_10b/calibration_r16_rerun/sample_464", "wolverine_general/calibration_r15_noflow_rerun/sample_392", "gulkana_added_10b/calibration_r16_s43_rerun/sample_434", "gulkana_added_10b/calibration_r16_s43_rerun/sample_261", "gulkana_general/calibration_r16_rerun/sample_461", "lemon_stream_grus/onestage_rerun/sample_819", "lemon_general_stream/onestage_rerun/sample_625"]
for r in R:
    for l in ("height2", "slope"):
        d = n.Dataset([x for x in glob.glob(f"runs/{r}_{l}/output/*_day.nc") if "spinup" not in x][0]); A = np.ma.filled(d["DOMarea_mean"][:].astype(float), 0); A[(A < 0) | (A > 1e10)] = 0
        s = np.ma.filled(d["scalarSWE_mean"][:, :, 0].astype(float), np.nan); s = np.where((s < 0) | (s > 1e8), np.nan, s); Y = len(s) // 365
        w = A[:, :, 0]; land = np.nansum(np.nan_to_num(s) * w, 1) / w.sum(1); pk = np.mean([land[i * 365:(i + 1) * 365].max() for i in range(Y)]); mn = [land[i * 365:(i + 1) * 365].min() for i in range(Y)]
        G = [k for k in d.variables if k.startswith("basin__GlacierArea")][0]; g = np.ma.filled(d[G][:].astype(float), 0).reshape(len(s), -1).sum(1)
        print(f"{r.split('/')[0]:22s}{r[-3:]} {l:8s} land peak SWE {pk:6.0f} mm, summer-minimum SWE first/last {mn[0]:5.0f} {mn[-1]:5.0f}; glacier area {g[400] / 1e6:6.2f} -> {g[-1] / 1e6:6.2f} km2")
s = [x for x in glob.glob("runs/wolverine_added_10b/calibration_r16_rerun/sample_464_slope/state/*restart*.nc")][0]; d = n.Dataset(s); print("SUMMA's updated Wolverine", "aspect", d["DOMaspect"][0].round(0).tolist(), "net slope", d["DOMnet_slope"][0].round(3).tolist())
