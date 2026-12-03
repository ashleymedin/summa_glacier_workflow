"""Manning n of each reach of a stream case, written as man_n into its topology.nc (mizuRoute reads it in place of mann_n).

Jarrett (1984) for high-gradient streams, n = c S^0.38 R^-0.16 (c = 0.39), with the coefficient c fitted to the gauge's own
open-water channel measurements since 2000 where they exist (USGS channel-measurements: flow, width, area, velocity), as the
median over them of c = R^(2/3) S^(1/2) / V / (S^0.38 R^-0.16), R = area/width and S the slope of the case's reach at the gauge.
A gauge without such measurements (fewer than 8, or not USGS, e.g. Water Survey of Canada) keeps Jarrett's 0.39. Each reach then
gets n at its hydraulic radius at its mean flow, the normal depth of a wide channel solved with n:
    y = (c Q S^-0.12 / W)^(1/1.8267),  n = c S^0.38 y^-0.16,
with Q = ref_runoff x the area above the reach and W the mizuRoute width, wscale x the square root of that area.

    python reach_roughness.py runs/<case>/topology.nc runs/<case>/mizuroute.param --ref-runoff 1.207e-8 --gauge usgs:15564879 [--gauge-seg 3]
"""
import argparse
import json
import os
import re
import urllib.request

import numpy as np
from netCDF4 import Dataset

HERE = os.path.dirname(os.path.abspath(__file__))
MEASUREMENTS = os.path.join(HERE, "data", "external", "usgs_measurements")
API = "https://api.waterdata.usgs.gov/ogcapi/v0/collections/channel-measurements/items?monitoring_location_id=USGS-{}&limit=10000&f=json"
JARRETT = 0.39
MIN_MEASUREMENTS = 8


def usgs_measurements(site):
    """Open-water channel measurements since 2000 at a USGS gauge, as (Q m3/s, W m, A m2, V m/s) arrays; fetched once."""
    path = os.path.join(MEASUREMENTS, f"ch_{site}.json")
    if not os.path.exists(path):
        os.makedirs(MEASUREMENTS, exist_ok=True)
        with urllib.request.urlopen(API.format(site), timeout=120) as r:
            open(path, "wb").write(r.read())
    rows = [f["properties"] for f in json.load(open(path))["features"]]

    def num(p, k, scale):
        try:
            return float(p[k]) * scale
        except (TypeError, ValueError, KeyError):
            return np.nan
    m = np.array([(num(p, "channel_flow", 0.0283168), num(p, "channel_width", 0.3048), num(p, "channel_area", 0.092903),
                   num(p, "channel_velocity", 0.3048)) for p in rows
                  if p.get("measurement_type") != "Ice" and str(p.get("time", ""))[:4] >= "2000"]).reshape(-1, 4)
    return m[np.all(m > 0, axis=1)]


def gauge_coefficient(gauge, slope):
    """Jarrett's coefficient at a gauge ('usgs:<site>', or anything else for none) on a reach of this slope, and the count."""
    source, _, site = (gauge or "").partition(":")
    if source != "usgs" or not site:
        return JARRETT, 0
    m = usgs_measurements(site)
    if len(m) < MIN_MEASUREMENTS:
        return JARRETT, len(m)
    R, V = m[:, 2] / m[:, 1], m[:, 3]
    return float(np.median(R**(2 / 3) * np.sqrt(slope) / V / (slope**0.38 * R**-0.16))), len(m)


def reach_n(c, Q, S, W):
    """Jarrett's n at the hydraulic radius of normal flow Q on a wide channel of width W and slope S."""
    y = (c * Q * S**-0.12 / W)**(1 / (5 / 3 + 0.16))
    return c * S**0.38 * y**-0.16, y


def set_reach_roughness(topology, routing, ref_runoff, gauge, gauge_seg=None):
    """man_n of every reach of topology from the gauge's coefficient; returns the coefficient and the per-reach (id, n, y)."""
    wscale = float(re.search(r"(?m)^\s*wscale\s*=\s*(\S+)", open(routing).read()).group(1))
    with Dataset(topology, "r+") as t:
        seg, down = t["segId"][:].tolist(), t["downSegId"][:].tolist()
        slope = np.maximum(t["slope"][:].astype(float), 1e-4)
        local = {s: 0.0 for s in seg}
        for s, a in zip(t["hruToSegId"][:].tolist(), t["area"][:].astype(float)):
            local[s] += a

        def above(s):
            return local[s] + sum(above(u) for u, d in zip(seg, down) if d == s)
        area = np.array([above(s) for s in seg])
        ix = seg.index(gauge_seg) if gauge_seg else next(i for i, d in enumerate(down) if d not in seg)
        c, count = gauge_coefficient(gauge, slope[ix])
        n, y = reach_n(c, ref_runoff * area, slope, wscale * np.sqrt(area))
        v = t["man_n"] if "man_n" in t.variables else t.createVariable("man_n", "f8", ("seg",))
        v.units = "s m-1/3"
        v.long_name = (f"Manning n, Jarrett (1984) at the mean-flow hydraulic radius, coefficient {c:.3f} "
                       + (f"fitted to {count} open-water measurements at {gauge}" if count >= MIN_MEASUREMENTS else "(no gauge measurements)"))
        v[:] = n
    return c, count, list(zip(seg, n, y))


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    p.add_argument("topology")
    p.add_argument("routing", help="the case's mizuroute.param, for wscale")
    p.add_argument("--ref-runoff", type=float, required=True, help="the gauge's mean runoff, m s-1")
    p.add_argument("--gauge", help="usgs:<site>; without one, Jarrett's coefficient")
    p.add_argument("--gauge-seg", type=int, help="the reach at the gauge, default the outlet")
    a = p.parse_args()
    c, count, rows = set_reach_roughness(a.topology, a.routing, a.ref_runoff, a.gauge, a.gauge_seg)
    print(f"coefficient {c:.3f} ({count} measurements at {a.gauge})" if count >= MIN_MEASUREMENTS else f"coefficient {c:.3f} (Jarrett)")
    for s, n, y in rows:
        print(f"  reach {s}: n {n:.3f}, mean-flow depth {y:.2f} m")


if __name__ == "__main__":
    main()
