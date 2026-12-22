"""Write Matanuska's bed stems and print each path: length, bed-stem length, slope, and whether the stem stays under the starting ice."""
import os, sys
HERE = os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")); sys.path.insert(0, HERE)
import numpy as np
from shapely.geometry import Point
import add_stream_grus as A
from domain_config import load_config
c = load_config(os.path.join(HERE, "domains", sys.argv[1]))
A.write_bed_stems(c)
ice = A.start_ice(c).buffer(30)
net = A.reaches(c, 1.0, True)
for k in range(1, len(c["grus"]) + 1):
    path, line, stem = A.gru_path(c, k), A.gru_line(c, k), A.bed_stem_of(c, k)
    s = "" if stem is None else f"; stem {stem.length/1000:.1f} km, {100*stem.intersection(ice).length/stem.length:.0f}% under the starting ice"
    print(f"R{k} -> {net[k]['down']}: reach {line.length/1000:.1f} km, path {path.length/1000:.1f} km, net length {net[k]['length']/1000:.1f} km, slope {net[k]['slope']:.4f}{s}", flush=True)
