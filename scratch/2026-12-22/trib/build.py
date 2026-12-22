#!/usr/bin/env python3
"""Wolverine's delta stream case with 95% of the starting upland moved to a second GRU, whose water runs down a tributary reach into the gauge's reach.
The new GRU has a land HRU per elevation band, a copy of that band's upland, and a stream HRU, a copy of the gauge reach's column on band 1's forcing (737 m).
The moved land takes its run-mean elevation in the parent, and the old HRUs' mean elevation and forcing follow, so each domain keeps its own air temperature and precipitation.
Land area, glaciers, lake, delta and parameters are unchanged. Writes runs/<case> beside the parent, its calibration linked: build.py <case> <length m> <slope>"""
import glob, os, shutil, sys
import netCDF4 as nc, numpy as np
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")); sys.path.insert(0, W)
from reach_roughness import set_reach_roughness
case, L, slope = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); P, D = f"{W}/runs/wolverine_stream_delta", f"{W}/runs/{case}"
SHARE, REACH, ELEV = 0.95, 3, 735.0  # REACH: the gauge reach's HRU index
ROWS = [0, 1, 2, 3, 0, 1, 2, 3]; NEW = [None] * 4 + [0, 1, 2, "reach"]
os.makedirs(D + "/forcing", exist_ok=True); shutil.rmtree(D + "/summa_inputs", ignore_errors=True); shutil.copytree(P + "/summa_inputs", D + "/summa_inputs"); shutil.copy(P + "/mizuroute.param", D)
if not os.path.lexists(D + "/onestage_s43"): os.symlink("../wolverine_stream_delta/onestage_s43", D + "/onestage_s43")
wscale = 0.00101793
with nc.Dataset(P + "/summa_inputs/coldState.nc") as s: up = np.array(s["DOMarea"][0, :3, 0]); 

day = [x for x in glob.glob(P + "/onestage_s43_rerun/sample_1048_heat/output/*_day.nc") if "spinup" not in x][0]
with nc.Dataset(day) as d: ua, uz = d["DOMarea_mean"][:, :3, 0], d["DOMelev_mean"][:, :3, 0]
zup = np.array((ua * uz).sum(0) / ua.sum(0)); LAPSE, GRAD = 0.006877, 0.00175  # localParamInfo.txt's tempLapseRate and precipElevGrad
take = SHARE * up; width = wscale * np.sqrt(take.sum()); area = L * width
with nc.Dataset(P + "/summa_inputs/attributes.nc") as s: total = float(s["HRUarea"][:].sum()); A0, Z0 = np.array(s["HRUarea"][:3]), np.array(s["elevation"][:3])
zold = (A0 * Z0 - take * zup) / (A0 - take)
DZ = np.array([*(zold - Z0), 0, *(zup - Z0), 0]); print("band means", Z0.round(1), "to", zold.round(1), "; moved land at", zup.round(1))
print(f"{case}: upland moved {take.round(0)} m2; tributary {L:.0f} m x {width:.2f} m = {area:.0f} m2, slope {slope}")


def copy(src, dst, edit, rows=ROWS, grus=2):
    with nc.Dataset(src) as s, nc.Dataset(dst, "w") as d:
        d.setncatts({k: s.getncattr(k) for k in s.ncattrs()})
        for k, v in s.dimensions.items(): d.createDimension(k, None if v.isunlimited() else len(rows) if k == "hru" else grus if k == "gru" else len(v))
        for k, v in s.variables.items():
            v.set_auto_mask(False); fill = getattr(v, "_FillValue", None); o = d.createVariable(k, v.dtype, v.dimensions, fill_value=fill); o.setncatts({q: v.getncattr(q) for q in v.ncattrs() if q != "_FillValue"}); o.set_auto_mask(False)
            a = v[:]
            if "hru" in v.dimensions: a = np.take(a, rows, axis=v.dimensions.index("hru"))
            if "gru" in v.dimensions: a = np.take(a, [0] * grus, axis=v.dimensions.index("gru"))
            o[:] = edit(k, v.dimensions, np.array(a))


def attr(k, dims, a):
    if k == "hruId": a[:] = range(1, 9)
    elif k == "gruId": a[:] = [1, 2]
    elif k == "hru2gruId": a[:] = [1] * 4 + [2] * 4
    elif k == "HRUarea": a[:3] -= take; a[4:7] = take; a[7] = area
    elif k == "elevation": a[:7] += DZ[:7]; a[7] = ELEV
    elif k in ("latitude", "longitude"): a[7] = a[0]
    elif k == "tan_slope": a[7] = slope
    elif k == "contourLength": a[4:7] *= SHARE; a[7] = L
    elif k == "streamSegId": a[7] = 2
    elif k in ("nGlac", "nWtld", "nGrid"): a[1] = 0
    elif "gru" in dims: a[..., 1] = 0  # no glacier grid
    return a


def cold(k, dims, a):
    if k == "hruId" or k == "hru": a[:] = range(1, 9)
    elif k == "gruId" or k == "gru": a[:] = [1, 2]
    elif "hru" in dims and "dom" in dims:
        assert dims[-2:] == ("hru", "dom"), (k, dims)
        for i in (4, 5, 6): a[..., i, 1:] = a[..., REACH, 2][..., None]  # the domains this HRU does not have
        if k == "DOMarea": a[..., :3, 0] -= take; a[..., 4:7, 0] = take; a[..., 7, 0] = 0; a[..., 7, 1] = area
        elif k == "DOMelev": a[..., 7, :2] = ELEV
        elif k == "DOMtan_slope": a[..., 7, :2] = slope
        elif k == "DOMcontourLength": a[..., 4:7, 0] *= SHARE; a[..., 7, :2] = L
    elif "gru" in dims and k not in ("updateJulDay",): a[..., 1] = 0
    return a


def trial(k, dims, a):
    if k == "hruId": a[:] = range(1, 9)
    elif k == "gruId": a[:] = [1, 2]
    return a


I = D + "/summa_inputs/"
copy(P + "/summa_inputs/attributes.nc", I + "attributes.nc", attr); copy(P + "/summa_inputs/coldState.nc", I + "coldState.nc", cold); copy(P + "/summa_inputs/trialParams.nc", I + "trialParams.nc", trial)
if os.path.exists(I + "coldState_cold.nc"): os.remove(I + "coldState_cold.nc")
with nc.Dataset(I + "trialParams.nc", "a") as d:  # the tributary dissipates its own slope, not the fall from the glacier's front
    v = d.createVariable("reachOutletElev", "f8", ("hru",)); v[:] = [377.0] * 7 + [0.0]
for f in sorted(glob.glob(P + "/forcing/*.nc")):
    o = D + "/forcing/" + os.path.basename(f)
    copy(f, o, lambda k, dims, a: np.arange(1, 9).astype(a.dtype) if k == "hruId" else a - LAPSE * DZ if k == "airtemp" else a * (1 + GRAD * DZ) if k == "pptrate" else a, rows=[0, 1, 2, 3, 0, 1, 2, 0])
with nc.Dataset(P + "/topology.nc") as s, nc.Dataset(D + "/topology.nc", "w") as d:
    d.createDimension("hru", 2); d.createDimension("seg", 2); land = float(take.sum() + area)
    val = {"hruId": [1, 2], "area": [total - float(take.sum()), land], "hruToSegId": [1, 2], "segId": [1, 2], "downSegId": [0, 1], "length": [float(s["length"][0]), L], "slope": [float(s["slope"][0]), slope]}
    for k, x in val.items(): v = d.createVariable(k, s[k].dtype, s[k].dimensions); v.units = getattr(s[k], "units", "-"); v[:] = x
print(set_reach_roughness(D + "/topology.nc", D + "/mizuroute.param", 2.167e-07, "usgs:15236900", 1))
with nc.Dataset(I + "attributes.nc") as a: print("area", a["HRUarea"][:].sum(), "was", total)
