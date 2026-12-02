#!/usr/bin/env python3
"""Give the upland soil an organic mat: the soil parameters of trialParams.nc get a depth dimension, with organic values in the
upland layers above --depth and the existing (dom, hru) values below.

The organic values are fibric-hemic peat: porosity 0.9, conductivity 1e-4 m s-1 and solid density 1300 kg m-3
(Letts et al. 2000; Lawrence and Slater 2008), so thCondSoil funcSoilWet gives it a dry conductivity of about 0.08 W m-1 K-1;
van Genuchten alpha 5 m-1 and n 1.5 (Schwaerzel et al. 2006); residual water 0.05, kept under the wilting point. No sand, so
its wet solids take funcSoilWet's clay value. Layers are whole: the mat ends at the layer interface nearest --depth.

    ./organic_layer.py runs/slate_stream_kfix/summa_inputs --depth 0.25
    ./organic_layer.py inputs_org --depth 0.1 --set k_soil=3e-4
"""

import argparse
import os

import netCDF4 as nc4
import numpy as np

UPLAND = 1
ORGANIC = {"theta_sat": 0.9, "theta_res": 0.05, "vGn_alpha": -5.0, "vGn_n": 1.5, "k_soil": 1e-4,
           "soil_dens_intr": 1300., "frac_sand": 0.0, "frac_clay": 0.1, "frac_silt": 0.9}


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    p.add_argument("settings", help="a case's summa_inputs folder")
    p.add_argument("--depth", type=float, required=True, help="mat thickness (m), rounded to a layer interface")
    p.add_argument("--set", action="append", default=[], metavar="NAME=VALUE", help="another organic value")
    a = p.parse_args()
    organic = dict(ORGANIC, **{k: float(v) for k, v in (s.split("=") for s in a.set)})
    with nc4.Dataset(os.path.join(a.settings, "coldState.nc")) as c:
        hru_dom = lambda name: np.asarray(c[name][:]).reshape(c[name].shape[-2:])  # (hru, dom), with or without scalarv
        dom_type = hru_dom("domType").astype(int).T  # (dom, hru)
        dz = c["mLayerDepth"][:]  # (midToto, hru, dom)
        n_soil = hru_dom("nSoil")
        n_bed = hru_dom("nBedrock") if "nBedrock" in c.variables else np.zeros_like(n_soil)  # SUMMA adds bedrock layers itself
    k = np.flatnonzero(dom_type[0] == UPLAND)[0]
    n_hyd = int(n_soil[k, 0] - n_bed[k, 0])
    bottom = np.cumsum(np.ma.compressed(dz[:, k, 0]))[:n_hyd]
    n_org = int(np.argmin(np.abs(bottom - a.depth))) + 1
    path = os.path.join(a.settings, "trialParams.nc")
    old = os.path.join(a.settings, "trialParams_noOrganic.nc")
    with nc4.Dataset(path) as t:
        layered = "depth" in t.dimensions
    if not layered:  # a fresh build's file; a layered one is redone from the copy kept the first time
        os.replace(path, old)
    with nc4.Dataset(old) as src, nc4.Dataset(path, "w") as dst:
        for name, dim in src.dimensions.items():
            dst.createDimension(name, len(dim))
        dst.createDimension("depth", n_hyd)
        for name, var in src.variables.items():
            if name in organic:
                v = np.repeat(np.asarray(var[:])[:, None, :], n_hyd, axis=1)  # (dom, depth, hru)
                for d, h in zip(*np.nonzero(dom_type == UPLAND)):
                    v[d, :n_org, h] = organic[name]
                dst.createVariable(name, "f8", ("dom", "depth", "hru"))[:] = v
            else:
                dst.createVariable(name, var.dtype, var.dimensions)[:] = var[:]
        missing = set(organic) - set(src.variables)
        if missing:
            raise SystemExit(f"{old} has no {', '.join(sorted(missing))}")
    print(f"{path}: organic mat in the top {n_org} upland layers ({bottom[n_org - 1]:.3f} m) of {n_hyd}")


if __name__ == "__main__":
    main()
