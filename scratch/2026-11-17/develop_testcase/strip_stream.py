#!/usr/bin/env python3
"""summa develop's gulkana_wolverine calibration test case from multi-calib's: the stream HRUs (domType 6) and
streamSegId dropped from attributes, cold state, trial parameters and forcing; the topology keeps develop's reaches,
each GRU's area the sum of its remaining HRUs. Wetland domains (domType 5) become empty domain slots again and their
parameters leave trialParams.nc, since develop has neither. Develop's text settings are left as they are.

    strip_stream.py <multi-calib test folder> <develop test folder>
"""
import glob
import os
import sys

import netCDF4 as nc4
import numpy as np


def dom_type(c):
    """domType as (hru, dom), from a cold state (scalarv, hru, dom) or a spun-up restart (hru, dom)."""
    t = np.ma.filled(c["domType"][:], -1)
    return t[0] if t.ndim == 3 else t


def stream_hrus(folder):
    with nc4.Dataset(os.path.join(folder, "summa_inputs", "coldState.nc")) as c:
        t = dom_type(c)  # (hru, dom)
    return np.any(t == 6, axis=1)


# wetland parameters develop does not have
WETLAND_VARS = ("wetlandMinDepth", "wetlandMaxArea", "wetlandShape", "wetlandSedConc", "wetlandSettleVel", "lakeFetch",
                "wetlandFeedsNext", "wetlandUseMask", "wetlandFlatArea", "wetlandStorageK", "wetlandPoolCooling")


def wetland_slots(folder):
    """(hru, dom) of the wetland domains."""
    with nc4.Dataset(os.path.join(folder, "summa_inputs", "coldState.nc")) as c:
        return dom_type(c) == 5


def copy_without(src, dst, drop, skip_vars=("streamSegId",), wetland=None):
    """src to dst with the hru positions in drop removed along every hru axis; with wetland, the (hru, dom) slots
    it marks set to each variable's fill value, as an empty domain slot."""
    keep = np.where(~drop)[0]
    with nc4.Dataset(src) as s, nc4.Dataset(dst + ".tmp", "w", format=s.data_model) as d:
        empty = tuple(np.argwhere(dom_type(s) == -1)[0]) if wetland is not None else None  # an unused (hru, dom) slot
        d.setncatts({k: s.getncattr(k) for k in s.ncattrs()})
        for name, dim in s.dimensions.items():
            size = len(keep) if name == "hru" else len(dim)
            d.createDimension(name, None if dim.isunlimited() else size)
        for name, v in s.variables.items():
            if name in skip_vars:
                continue
            fill = v.getncattr("_FillValue") if "_FillValue" in v.ncattrs() else None
            out = d.createVariable(name, v.datatype, v.dimensions, fill_value=fill)
            out.setncatts({k: v.getncattr(k) for k in v.ncattrs() if k != "_FillValue"})
            v.set_auto_maskandscale(False)
            out.set_auto_maskandscale(False)
            data = v[:]
            if wetland is not None and "dom" in v.dimensions and "hru" in v.dimensions:
                ih, idm = v.dimensions.index("hru"), v.dimensions.index("dom")
                mask = np.expand_dims(wetland if ih < idm else wetland.T,
                                      [k for k in range(data.ndim) if k not in (ih, idm)])
                if fill is None:  # a restart: the value the model writes in an unused slot
                    fill = np.take(np.take(data, [empty[0]], axis=ih), [empty[1]], axis=idm)
                data = np.where(np.broadcast_to(mask, data.shape), fill, data)
            if "hru" in v.dimensions:
                data = np.take(data, keep, axis=v.dimensions.index("hru"))
            out[:] = data
    os.replace(dst + ".tmp", dst)


def main():
    mc, dev = (os.path.abspath(p) for p in sys.argv[1:3])
    drop = stream_hrus(mc)
    print(f"dropping HRU positions {list(np.where(drop)[0])}")
    wet = wetland_slots(mc)
    print(f"emptying wetland domain slots (hru, dom) {[tuple(x) for x in np.argwhere(wet).tolist()]}")
    copy_without(os.path.join(mc, "summa_inputs", "attributes.nc"), os.path.join(dev, "summa_inputs", "attributes.nc"), drop)
    copy_without(os.path.join(mc, "summa_inputs", "coldState.nc"), os.path.join(dev, "summa_inputs", "coldState.nc"), drop,
                 wetland=wet)
    copy_without(os.path.join(mc, "summa_inputs", "trialParams.nc"), os.path.join(dev, "summa_inputs", "trialParams.nc"), drop,
                 skip_vars=("streamSegId",) + WETLAND_VARS)
    names = sorted(os.path.basename(p) for p in glob.glob(os.path.join(mc, "forcing", "*.nc")))
    for n in names:
        copy_without(os.path.join(mc, "forcing", n), os.path.join(dev, "forcing", n), drop)
    with nc4.Dataset(os.path.join(dev, "summa_inputs", "attributes.nc")) as a:
        area = np.asarray(a["HRUarea"][:], float)
        gru = np.asarray(a["hru2gruId"][:])
    with nc4.Dataset(os.path.join(dev, "topology.nc"), "a") as t:
        t["area"][:] = [area[gru == g].sum() for g in np.asarray(t["hruId"][:])]
        print("topology areas (km2):", np.round(t["area"][:] / 1e6, 2))
    print(f"{len(names)} forcing files")


if __name__ == "__main__":
    main()
