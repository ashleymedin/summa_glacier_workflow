"""Lemon's per-GRU paths (bed stem + reach) over the GRUs and the bed DEM. Usage: stems.py OUT.png"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../.."))
import geopandas as gpd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, rasterio, numpy as np
from rasterio.warp import reproject, calculate_default_transform, Resampling
from domain_config import load_config
import add_stream_grus as A
c = load_config("domains/lemon_creek_grus.yaml"); crs = c["utm_crs"]
grus = gpd.read_file(f"{c['project_dir']}/shapefiles/catchment/{c['domain']}_GRUs.shp").to_crs(crs)
hrus = gpd.read_file(f"{c['project_dir']}/shapefiles/catchment/{c['domain']}_HRUs_elevation.shp").to_crs(crs)
fig, ax = plt.subplots(figsize=(8, 8))
with rasterio.open(f"{c['project_dir']}/attributes/elevation/dem/domain_{c['domain']}_bedrock_elv_utm.tif") as s:
    z = s.read(1, masked=True); b = s.bounds
    ax.imshow(z, extent=(b.left, b.right, b.bottom, b.top), cmap="terrain", alpha=0.6)
grus.boundary.plot(ax=ax, color="k", lw=1)
for k, col in zip((1, 2, 3), ("tab:red", "tab:blue", "tab:purple")):
    gpd.GeoSeries([A.gru_line(c, k)], crs=crs).plot(ax=ax, color=col, lw=2)
    s = A.bed_stem_of(c, k)
    if s is not None:
        gpd.GeoSeries([s], crs=crs).plot(ax=ax, color=col, lw=2, ls="--")
ax.set_title("Lemon: reach (solid) and bed stem (dashed) per GRU"); fig.savefig(sys.argv[1], dpi=110, bbox_inches="tight")
