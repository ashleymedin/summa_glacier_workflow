#!/usr/bin/env python3
"""Start a case's upland soil from the permafrost maps (hru_permafrost.csv of acquire_permafrost.py): each layer's temperature
from the ESA CCI annual ground-temperature profile, and on permafrost HRUs the layers below the active layer ice-saturated.

Temperature is interpolated in depth at each layer's mid-point between the surface (GST) and 1, 2, 5 and 10 m, held at
T10m below; only where ESA CCI covers half the HRU or more. SUMMA starts the bedrock from the deepest soil layer, so it
follows. An HRU is permafrost where ESA CCI covers half of it with a permafrost fraction over 50 % (--source cci, the
general setup), or where Jorgenson et al. (2008) map it continuous or discontinuous (--source jorgenson, the added-data
setup in Alaska; ESA CCI where Jorgenson has no class). Its layers whose top is below the ESA CCI active layer then hold
--frac of their porosity in water (the head set through van Genuchten, as soil_ice_rich.py), kept below freezing: the map's
ice classes count only excess ice beyond the pores, so even its low class is ice-saturated. A stream HRU, absent from the
table, takes its GRU's HRUs' values weighted by their cells. An HRU that ESA CCI covers less than half of takes the values
of the nearest covered HRU below it in its GRU; with none below it keeps its own.

--onto a spun-up state puts the permafrost HRUs' upland soil of --state into it: the spin-up's climate, one year at the
default parameters, thaws ground that is frozen. Every other domain and HRU keeps the spun-up state (spinup.py does this).

    ./soil_permafrost.py runs/gulkana_stream/summa_inputs data/domain_Gulkana/attributes/permafrost/hru_permafrost.csv
    ./soil_permafrost.py runs/gulkana_stream/summa_inputs <table> --source jorgenson --state coldState_cold.nc  # then spinup.py
    ./soil_permafrost.py runs/slate_stream_org/summa_inputs data/domain_SlateCreek/attributes/permafrost/hru_permafrost.csv --source jorgenson
"""
import argparse
import os

import netCDF4 as nc4
import numpy as np
import pandas as pd

TFREEZE = 273.16
UPLAND = 1
PROFILE = [(0., "GST"), (1., "T1m"), (2., "T2m"), (5., "T5m"), (10., "T10m")]


def fill_uncovered(t, elev, gru):
    """The ESA CCI values, and Jorgenson's class where glacier, of an HRU covered under half, from the nearest covered HRU below."""
    out, cci = t.copy(), ["cover", "PFR", "ALT"] + [k for _, k in PROFILE]
    for h in t.index:
        near = [k for k in t.index if gru[k] == gru[h] and t.loc[k, "cover"] >= 0.5]
        if t.loc[h, "cover"] >= 0.5 or not near:
            continue
        below = [k for k in near if elev[k] <= elev[h]]
        if not below:
            continue
        k = max(below, key=elev.get)
        out.loc[h, cci] = t.loc[k, cci]
        if "extent" in t and t.loc[h, "extent"] not in ("C", "D", "S", "I", "U"):
            out.loc[h, "extent"] = t.loc[k, "extent"]
        print(f"  HRU {h}: ESA CCI covers {t.loc[h, 'cover']:.2f} of it, takes HRU {k}'s values")
    return out


def hru_rows(table, hru_ids, gru_ids, elev):
    """The table's row for each HRU id, a stream HRU's from its GRU's HRUs weighted by cells."""
    t = table.set_index("hru")
    t = fill_uncovered(t[t.index.isin(hru_ids)], dict(zip(hru_ids, elev)), dict(zip(hru_ids, gru_ids)))
    num = t.select_dtypes("number").columns
    rows = {}
    for h, g in zip(hru_ids, gru_ids):
        if h in t.index:
            rows[h] = t.loc[h]
            continue
        members = [k for k, gg in zip(hru_ids, gru_ids) if gg == g and k in t.index]
        w = t.loc[members, "cells"].astype(float)
        r = pd.Series(dtype=object)
        r = pd.concat([r, pd.Series({c: np.nansum(t.loc[members, c] * w) / w[t.loc[members, c].notna()].sum()
                       if t.loc[members, c].notna().any() else np.nan for c in num}, dtype=object)])
        r["perm_jor"] = float(np.sum(w[t.loc[members, "extent"].isin(["C", "D"])]) / w.sum()) if "extent" in t else np.nan
        r["extent"] = "C" if r["perm_jor"] > 0.5 else ""
        rows[h] = r
    return rows


def is_permafrost(r, source):
    cci = r["cover"] >= 0.5 and r["PFR"] >= 50
    if source == "jorgenson" and isinstance(r.get("extent", ""), str) and r.get("extent", "") not in ("", "G"):
        return r["extent"] in ("C", "D")
    return bool(cci)


def put_onto(source, target, hrus):
    """The upland soil of these HRUs (indices) of one state file under the snow of another; bedrock it lacks takes the deepest temperature."""
    with nc4.Dataset(source) as c, nc4.Dataset(target, "a") as d:
        dom_type, ns0, nl0, n0 = (np.asarray(c[v][:]).reshape(c[v].shape[-2:]) for v in ("domType", "nSnow", "nLake", "nSoil"))
        ns1, nl1, n1 = (np.ma.filled(d[v][:], 0).reshape(d[v].shape[-2:]) for v in ("nSnow", "nLake", "nSoil"))
        at = {int(x): i for i, x in enumerate(d["hruId"][:])}  # a restart orders the HRUs by GRU, a cold state by id
        for h, m in zip(*np.nonzero(dom_type == UPLAND)):
            if h not in hrus:
                continue
            j = at[int(c["hruId"][h])]
            a, b, n, n_all = int(ns0[h, m] + nl0[h, m]), int(ns1[j, m] + nl1[j, m]), int(n0[h, m]), int(n1[j, m])
            if not np.allclose(c["mLayerDepth"][a:a + n, h, m], d["mLayerDepth"][b:b + n, j, m]):
                raise SystemExit(f"HRU index {h}: the two states' soil layers differ")
            for v in ("mLayerTemp", "mLayerVolFracIce", "mLayerVolFracLiq"):
                d[v][b:b + n, j, m] = c[v][a:a + n, h, m]
            d["mLayerTemp"][b + n:b + n_all, j, m] = c["mLayerTemp"][a + n - 1, h, m]
            d["mLayerMatricHead"][:n, j, m] = c["mLayerMatricHead"][:n, h, m]
            if "mLayerVolFracWat" in d.variables:
                d["mLayerVolFracWat"][b:b + n, j, m] = c["mLayerVolFracIce"][a:a + n, h, m] + c["mLayerVolFracLiq"][a:a + n, h, m]
            if "mLayerEnthalpy" in d.variables:  # missing: SUMMA computes it from the temperature
                d["mLayerEnthalpy"][b:b + n_all, j, m] = -9999.0


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    p.add_argument("inputs", help="a case's summa_inputs folder")
    p.add_argument("table", help="the domain's hru_permafrost.csv")
    p.add_argument("--source", choices=("cci", "jorgenson"), default="cci", help="which map says where permafrost is")
    p.add_argument("--frac", type=float, default=0.9, help="water below the active layer, a fraction of porosity")
    p.add_argument("--state", default="coldState.nc", help="the state file to change (coldState_cold.nc of a spun-up case)")
    p.add_argument("--onto", help="a spun-up state file of the same folder to put the permafrost HRUs' upland soil of --state into")
    a = p.parse_args()
    table = pd.read_csv(a.table, keep_default_na=False, na_values=["", "nan", "NaN"])
    with nc4.Dataset(os.path.join(a.inputs, "attributes.nc")) as at:
        hru_ids, gru_ids = [int(x) for x in at["hruId"][:]], [int(x) for x in at["hru2gruId"][:]]
        elev = [float(x) for x in at["elevation"][:]]
    rows = hru_rows(table, hru_ids, gru_ids, elev)
    with nc4.Dataset(os.path.join(a.inputs, "trialParams.nc")) as t:
        par = {v: np.asarray(t[v][:]) for v in ("theta_sat", "theta_res", "vGn_alpha", "vGn_n")}
    with nc4.Dataset(os.path.join(a.inputs, a.state), "a") as c:
        if "hruId" in c.variables and [int(x) for x in c["hruId"][:]] != hru_ids:
            raise SystemExit(f"{a.state} orders its HRUs by GRU (a restart), not as attributes.nc: change coldState_cold.nc with --onto")
        shape2 = lambda v: np.asarray(c[v][:]).reshape(c[v].shape[-2:]).astype(int)  # (hru, dom), with or without scalarv
        dom_type, n_soil, n_snow = shape2("domType"), shape2("nSoil"), shape2("nSnow")
        n_bed = shape2("nBedrock") if "nBedrock" in c.variables else np.zeros_like(n_soil)
        head, liq, temp, dz = c["mLayerMatricHead"][:], c["mLayerVolFracLiq"][:], c["mLayerTemp"][:], c["mLayerDepth"][:]
        for h, d in zip(*np.nonzero(dom_type == UPLAND)):
            r, ns, n = rows[hru_ids[h]], n_snow[h, d], n_soil[h, d] - n_bed[h, d]
            depth = np.asarray(dz[ns:ns + n, h, d], float)
            top = np.concatenate([[0.], np.cumsum(depth)[:-1]])
            mid = top + depth / 2
            note = []
            if r["cover"] >= 0.5 and np.isfinite(r["T1m"]):
                z, tv = zip(*[(zz, r[k]) for zz, k in PROFILE])
                n_all = n_soil[h, d]  # bedrock layers a cold state already holds follow the profile too
                dz_all = np.asarray(dz[ns:ns + n_all, h, d], float)
                mid_all = np.cumsum(dz_all) - dz_all / 2
                temp[ns:ns + n_all, h, d] = TFREEZE + np.interp(mid_all, z, tv)
                note.append(f"T {np.interp(mid_all[0], z, tv):+.2f} to {np.interp(mid_all[-1], z, tv):+.2f} C over {n_all} layers")
            if is_permafrost(r, a.source):
                alt = r["ALT"] if np.isfinite(r["ALT"]) else 0.
                ice = top >= alt - 1e-6
                v = {k: (x[d, :n, h] if x.ndim == 3 else np.full(n, x[d, h])) for k, x in par.items()}
                m = 1 - 1 / v["vGn_n"]
                rel = (a.frac * v["theta_sat"] - v["theta_res"]) / (v["theta_sat"] - v["theta_res"])
                hh = -((rel ** (-1 / m) - 1) ** (1 / v["vGn_n"])) / np.abs(v["vGn_alpha"])
                head[:n, h, d] = np.where(ice, hh, head[:n, h, d])
                liq[ns:ns + n, h, d] = np.where(ice, a.frac * v["theta_sat"], liq[ns:ns + n, h, d])
                temp[ns:ns + n, h, d] = np.where(ice, np.minimum(temp[ns:ns + n, h, d], TFREEZE - 0.5), temp[ns:ns + n, h, d])
                note.append(f"permafrost, ice-saturated below {alt:.2f} m ({ice.sum()} of {n} layers)")
            print(f"  HRU {hru_ids[h]} dom {d + 1}: " + ("; ".join(note) if note else "unchanged (no ESA CCI cover, no permafrost)"))
        c["mLayerMatricHead"][:], c["mLayerVolFracLiq"][:], c["mLayerTemp"][:] = head, liq, temp
    print(f"{a.inputs}/{a.state}: upland soil from {a.table} ({a.source})")
    if a.onto:
        hrus = {i for i, h in enumerate(hru_ids) if is_permafrost(rows[h], a.source)}
        put_onto(os.path.join(a.inputs, a.state), os.path.join(a.inputs, a.onto), hrus)
        print(f"{a.inputs}/{a.onto}: upland soil of permafrost HRUs {sorted(hru_ids[i] for i in hrus)} put back from {a.state}")


if __name__ == "__main__":
    main()
