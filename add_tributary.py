#!/usr/bin/env python3
"""Side channels for a stream case: most of a GRU's starting upland moves to a new GRU whose water runs down a tributary reach into the old GRU's reach.

The new GRU has a land HRU for each of the old one's HRUs with upland, a copy of that upland, and a stream HRU, a copy of the reach's column.
The moved land takes its area-mean elevation in the cold state and the old HRUs' mean elevation and forcing follow, so each domain
keeps its own air temperature and precipitation. Land area, glaciers, lakes and parameters are unchanged. Parallel side streams are one reach:
as long as one of them, falling as far, with the water surface of all. The reach's width is written for every segment (SUMMA reads it from the topology),
and the tributary alone gets streamSnowWidth, so the upland's snow covers it while it lasts.

    python add_tributary.py runs/lemon_stream_grus runs/lemon_stream_trib --gru 3 --length 1351 --fall 582 --surface 12000 --elevation 604 --ref-runoff 1.692e-07 --gauge usgs:15052000 --gauge-seg 3
"""
import argparse
import glob
import os
import re
import shutil

import netCDF4 as nc
import numpy as np

from reach_roughness import set_reach_roughness


def param(inputs, name):
    """A parameter's default in localParamInfo.txt."""
    return float(next(l for l in open(f"{inputs}/localParamInfo.txt") if l.split("|")[0].strip() == name).split("|")[1].replace("d", "e"))


def copy(src, dst, hrus, grus, edit):
    """src written to dst with the hru and gru rows taken in the given order, each variable passed through edit(name, dims, array)."""
    with nc.Dataset(src) as s, nc.Dataset(dst, "w") as d:
        d.setncatts({k: s.getncattr(k) for k in s.ncattrs()})
        for k, v in s.dimensions.items():
            d.createDimension(k, None if v.isunlimited() else len(hrus) if k == "hru" else len(grus) if k == "gru" else len(v))
        for k, v in s.variables.items():
            v.set_auto_mask(False)
            o = d.createVariable(k, v.dtype, v.dimensions, fill_value=getattr(v, "_FillValue", None))
            o.setncatts({q: v.getncattr(q) for q in v.ncattrs() if q != "_FillValue"})
            o.set_auto_mask(False)
            a = v[:]
            if "hru" in v.dimensions:
                a = np.take(a, hrus, axis=v.dimensions.index("hru"))
            if "gru" in v.dimensions:
                a = np.take(a, grus, axis=v.dimensions.index("gru"))
            o[:] = edit(k, v.dimensions, np.array(a))


def add_tributary(parent, case, gru, length, fall, surface, elevation, ref_runoff, gauge, gauge_seg=None, share=0.95):
    P, D = parent, case
    I, J = f"{P}/summa_inputs", f"{D}/summa_inputs"
    os.makedirs(f"{D}/forcing", exist_ok=True)
    shutil.rmtree(J, ignore_errors=True)
    shutil.copytree(I, J)
    for f in ("coldState_cold.nc",):  # the cold state before the parent's spin-up, of the old HRUs
        if os.path.exists(f"{J}/{f}"):
            os.remove(f"{J}/{f}")
    shutil.copy(f"{P}/mizuroute.param", D)
    slope = fall / length
    with nc.Dataset(f"{I}/attributes.nc") as a:
        ids, h2g, seg, z, A = (np.ma.filled(a[k][:]) for k in ("hruId", "hru2gruId", "streamSegId", "elevation", "HRUarea"))
        gid = np.ma.filled(a["gruId"][:])
    with nc.Dataset(f"{I}/coldState.nc") as c:
        cid = np.ma.filled(c["hruId"][:])
        up = {int(h): float(np.ma.filled(c["DOMarea"][0, i, 0], 0)) for i, h in enumerate(cid)}
        zu = {int(h): float(np.ma.filled(c["DOMelev"][0, i, 0], 0)) for i, h in enumerate(cid)}
    land = [i for i in range(len(ids)) if h2g[i] == gru and seg[i] <= 0 and up[int(ids[i])] > 0]
    reach = next(i for i in range(len(ids)) if h2g[i] == gru and seg[i] > 0)
    n0, k = len(ids), len(land)
    take = np.array([share * up[int(ids[i])] for i in land])
    zt = np.array([zu[int(ids[i])] for i in land])
    zold = np.array([(A[i] * z[i] - t * q) / (A[i] - t) for i, t, q in zip(land, take, zt)])
    near = land[int(np.argmin(np.abs(zt - elevation)))]  # the HRU whose forcing the tributary takes, moved to its height
    new_id = int(ids.max()) + 1 + np.arange(k + 1)
    new_gru, new_seg, old_seg = int(gid.max()) + 1, int(seg.max()) + 1, int(seg[reach])
    dz = np.zeros(n0 + k + 1)
    dz[land] = zold - z[land]
    dz[n0:n0 + k] = zt - z[land]
    dz[-1] = elevation - z[near]
    gi = int(np.where(gid == gru)[0][0])
    grows = [*range(len(gid)), gi]
    print(f"{os.path.basename(case)}: {take.sum() / 1e6:.2f} km2 of GRU {gru}'s upland to GRU {new_gru}; tributary {length:.0f} m falling {fall:.0f} m, "
          f"{surface:.0f} m2 of water; old HRUs' mean elevation {np.round(z[land])} to {np.round(zold)}, the moved land's {np.round(zt)}")

    def attr(key, dims, a):
        if key == "hruId":
            a[n0:] = new_id
        elif key == "gruId":
            a[-1] = new_gru
        elif key == "hru2gruId":
            a[n0:] = new_gru
        elif key == "HRUarea":
            a[land] -= take
            a[n0:n0 + k] = take
            a[-1] = surface
        elif key == "elevation":
            a[land] = zold
            a[n0:n0 + k] = zt
            a[-1] = elevation
        elif key == "tan_slope":
            a[-1] = slope
        elif key == "contourLength":
            a[n0:n0 + k] *= share
            a[-1] = length
        elif key == "streamSegId":
            a[-1] = new_seg
        elif key in ("nGlac", "nWtld", "nGrid"):
            a[-1] = 0
        elif "gru" in dims:
            a[..., -1] = 0  # no glacier grid
        return a

    pos = {int(h): i for i, h in enumerate(cid)}  # the cold state may list its HRUs in another order
    crows = [*range(n0), *(pos[int(ids[i])] for i in land), pos[int(ids[reach])]]
    miss = pos[int(ids[reach])]

    def cold(key, dims, a):
        if key in ("hruId", "hru"):
            a[n0:] = new_id
        elif key in ("gruId", "gru"):
            a[-1] = new_gru
        elif "hru" in dims and "dom" in dims:
            for i in range(n0, n0 + k):
                a[..., i, 1:] = a[..., miss, 2][..., None]  # the domains this HRU does not have
            if key == "DOMarea":
                for i, t in zip(land, take):
                    a[0, pos[int(ids[i])], 0] -= t
                a[0, n0:n0 + k, 0] = take
                a[0, -1, 0], a[0, -1, 1] = 0, surface
            elif key == "DOMelev":
                a[0, -1, :2] = elevation
            elif key == "DOMtan_slope":
                a[0, -1, :2] = slope
            elif key == "DOMcontourLength":
                a[0, n0:n0 + k, 0] *= share
                a[0, -1, :2] = length
        elif "gru" in dims and key != "updateJulDay":
            a[..., -1] = 0
        return a

    def trial(key, dims, a):
        if key == "hruId":
            a[n0:] = new_id
        elif key == "gruId":
            a[-1] = new_gru
        return a

    copy(f"{I}/attributes.nc", f"{J}/attributes.nc", [*range(n0), *land, reach], grows, attr)
    copy(f"{I}/coldState.nc", f"{J}/coldState.nc", crows, grows, cold)
    with nc.Dataset(f"{I}/trialParams.nc") as t:
        assert np.array_equal(np.ma.filled(t["hruId"][:]), ids), "trialParams.nc lists the HRUs in another order"
    copy(f"{I}/trialParams.nc", f"{J}/trialParams.nc", [*range(n0), *land, reach], grows, trial)
    with nc.Dataset(f"{J}/trialParams.nc", "a") as t:
        try:
            out = param(I, "reachOutletElev")
        except StopIteration:
            out = 0.0
        if out > 0:  # the tributary dissipates its own slope's heat, not the fall from the glacier's front
            t.createVariable("reachOutletElev", "f8", ("hru",))[:] = [out] * (n0 + k) + [0.0]
        t.createVariable("streamSnowWidth", "f8", ("hru",))[:] = [0.0] * (n0 + k) + [50.0]
    p = f"{J}/localParamInfo.txt"
    if not any(l.startswith("streamSnowWidth") for l in open(p)):
        open(p, "a").write("streamSnowWidth           |     0.000000 |       0.0000 |      50.0000\n")
    lapse, grad = param(I, "tempLapseRate"), param(I, "precipElevGrad")
    frows = [*range(n0), *land, near]
    for f in sorted(glob.glob(f"{P}/forcing/*.nc")):
        copy(f, f"{D}/forcing/{os.path.basename(f)}", frows, [], lambda key, dims, a: np.concatenate([a[:n0], new_id]).astype(a.dtype) if key == "hruId"
             else a - lapse * dz if key == "airtemp" else a * (1 + grad * dz) if key == "pptrate" else a)
    w = float(re.search(r"(?m)^\s*wscale\s*=\s*(\S+)", open(f"{D}/mizuroute.param").read()).group(1))
    with nc.Dataset(f"{P}/topology.nc") as s:
        T = {v: np.ma.filled(s[v][:]).tolist() for v in s.variables}
        meta = {v: (s[v].dtype, s[v].dimensions, getattr(s[v], "units", "-")) for v in s.variables}
    above = lambda q: sum(a for a, h in zip(T["area"], T["hruToSegId"]) if h == q) + sum(above(u) for u, d in zip(T["segId"], T["downSegId"]) if d == q)  # noqa: E731
    width = T.get("width") or [w * np.sqrt(above(q)) for q in T["segId"]]
    moved = float(take.sum())
    T["area"][T["hruId"].index(gru)] -= moved
    for v, x in {"hruId": new_gru, "area": moved + surface, "hruToSegId": new_seg, "segId": new_seg, "downSegId": old_seg, "length": length, "slope": slope, "man_n": 0.1}.items():
        if v in T:
            T[v].append(x)
    with nc.Dataset(f"{D}/topology.nc", "w") as d:
        d.createDimension("hru", len(T["hruId"]))
        d.createDimension("seg", len(T["segId"]))
        for v, (dt, dims, u) in meta.items():
            if v == "width":
                continue
            o = d.createVariable(v, dt, dims)
            o.units, o[:] = u, T[v]
        o = d.createVariable("width", "f8", ("seg",))
        o.units, o[:] = "m", [*width, surface / length]
    c, m, rows = set_reach_roughness(f"{D}/topology.nc", f"{D}/mizuroute.param", ref_runoff, gauge, gauge_seg)
    print("widths", np.round([*width, surface / length], 2), "Manning n", {s: round(float(n), 3) for s, n, _ in rows})
    with nc.Dataset(f"{J}/attributes.nc") as a, nc.Dataset(f"{J}/coldState.nc") as c:
        x = np.ma.filled(c["DOMarea"][0], 0)
        x = {int(h): float(np.where(x[i] > 0, x[i], 0).sum()) for i, h in enumerate(c["hruId"][:])}
        for h, q in zip(a["hruId"][:], a["HRUarea"][:]):
            if abs(x[int(h)] / q - 1) > 1e-3:
                print(f"  HRU {h}: domains {x[int(h)]:.0f} m2, HRU {q:.0f} m2")
        print(f"area {a['HRUarea'][:].sum():.0f} m2, was {A.sum():.0f}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    p.add_argument("parent")
    p.add_argument("case")
    p.add_argument("--gru", type=int, required=True, help="the GRU whose upland gets the tributary")
    p.add_argument("--length", type=float, required=True, help="one side stream's length (m)")
    p.add_argument("--fall", type=float, required=True, help="one side stream's fall (m)")
    p.add_argument("--surface", type=float, required=True, help="water surface of all the side streams (m2)")
    p.add_argument("--elevation", type=float, required=True, help="their mean elevation (m)")
    p.add_argument("--ref-runoff", type=float, required=True, help="the gauge's mean runoff (m s-1)")
    p.add_argument("--gauge", required=True, help="usgs:<site>, for Manning's n")
    p.add_argument("--gauge-seg", type=int, help="the reach at the gauge, default the outlet")
    p.add_argument("--share", type=float, default=0.95, help="of the starting upland that drains to them")
    a = p.parse_args()
    add_tributary(a.parent, a.case, a.gru, a.length, a.fall, a.surface, a.elevation, a.ref_runoff, a.gauge, a.gauge_seg, a.share)
