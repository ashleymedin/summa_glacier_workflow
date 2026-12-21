#!/usr/bin/env python3
"""Satellite images of each glacier's terminus and gauge, with the stream reach from the NHD and the model's:
plot_proglacial.py <out.pdf> [domain ...] (default wolverine gulkana; also lemon_creek, on Sentinel-2 with a closer panel)

Esri World Imagery (WorldView-2: Wolverine 29 Sep 2025, Gulkana 22 Jul 2024), fetched in each site's UTM zone, north up, so the axes are in
metres; Wolverine in (a), Gulkana in (b). Drawn over them, in each panel, the ice front found from the ArcticDEM strips (nhd_reach.py), the NHD stream from it to the gauge (dark blue,
dashed where NHD does not map it), with the model's stream length (cases.yaml) in the legend, or a split domain's reach of each GRU.
Gauges from the USGS monitoring-location service.
"""
import io
import os
import sys
import urllib.error
import urllib.request

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import patheffects
from PIL import Image
from pyproj import Transformer

from domain_config import load_config
from nhd_reach import model_reach_length

NAVY = "#08306b"  # as plot_basin_setup.py
LIGHT = [patheffects.withStroke(linewidth=4.0, foreground="white", alpha=0.5)]  # the line stays visible on dark water
HERE = os.path.dirname(os.path.abspath(__file__))
EPSG = {"lemon_creek": 32608, "wolverine": 32606, "gulkana": 32606, "matanuska": 32606}  # each site in its UTM zone, north up (Alaska Albers, 3338, the default, is turned)
URL = ("https://services.arcgisonline.com/arcgis/rest/services/World_Imagery/MapServer/export?"
       "bbox={},{},{},{}&bboxSR={}&imageSR={}&size={},{}&format=png&f=image")
# domain, title, gauge (lon, lat), terminus (lon, lat), panel centre (lon, lat), half width (m), features (label, lon, lat)
SITES = [("wolverine", "Wolverine Glacier and USGS 15236900", (-148.896667, 60.370556), (-148.9170, 60.3805), (-148.9100, 60.3763), 960,
          [("proglacial lake\n0.021 km$^2$", -148.9113, 60.3745), ("delta", -148.9160, 60.3772), ("bedrock gorge", -148.9200, 60.3792)]),
         ("gulkana", "Gulkana Glacier and USGS 15478040", (-145.468056, 63.240278), (-145.4260, 63.2586), (-145.4470, 63.2494), 1300,
          [("moraine and\nbraided outwash", -145.4420, 63.2470), ("Phelan Creek", -145.4640, 63.2440)])]
SITES.append(("lemon_creek", "Lemon Creek Glacier and USGS 15052000", (-134.4226873, 58.3915312), (-134.369, 58.4045), (-134.3935, 58.3955), 2550,
              [("Lake Thomas", -134.3850, 58.4090), ("lower lake", -134.3880, 58.4050), ("upper lake", -134.3815, 58.4135),
               ("Thomas Glacier", -134.3585, 58.4155), ("Ptarmigan Glacier", -134.3680, 58.3738), ("Lemon Creek\nGlacier", -134.3610, 58.3960)]))
# Matanuska's gauge at Palmer is 100 km below the ice, off its panel; its ice edge is the RGI 6.0 outline (no ArcticDEM front)
SITES.append(("matanuska", "Matanuska Glacier and USGS 15284000", (-149.0730639, 61.60862507), (-147.7497, 61.7864), (-147.7470, 61.7790), 3500,
              [("Matanuska Glacier", -147.7300, 61.7600)]))
END_SCENES = {"matanuska": ("S2B_MSIL2A_20260801T212519_R043_T06VVP_20260801T232136", "Sentinel-2, 2026-08-01")}  # an end image in place of Esri's
RGI_EDGE = {"matanuska": "RGI60-01.10557"}  # sites drawn with an RGI 6.0 outline in place of the ArcticDEM ice front
ESRI_DATES = {"wolverine": "WorldView-2, 2025-09-29", "gulkana": "WorldView-2, 2024-07-22", "lemon_creek": "Esri World Imagery"}  # the end images
# a domain drawn on a Sentinel-2 scene (item id, half width of a second, closer panel of it, its centre and features)
SCENES = {"lemon_creek": ("S2A_MSIL2A_20240818T201851_R071_T08VNK_20240819T014500", 1000, (-134.3745, 58.4080),
                          [("Lake Thomas", -134.3805, 58.4078), ("lower lake", -134.3835, 58.4025), ("upper lake", -134.3795, 58.4130)])}


def epsg(domain):
    return EPSG.get(domain, 3338)


def project(domain, lon, lat):
    return Transformer.from_crs(4326, epsg(domain), always_xy=True).transform(lon, lat)


def window(domain):
    """The area of a domain's image, as a (left, bottom, right, top) box in EPSG epsg(domain), or None."""
    for s in SITES:
        if s[0] == domain:
            x, y = project(domain, *s[4])
            return x - s[5], y - s[5], x + s[5], y + s[5]
    return None


def esri(cx, cy, half, code, n=1400, tries=5):
    """Esri World Imagery around a point of EPSG code."""
    import time
    for k in range(tries):  # the export service fails now and then
        try:
            img = Image.open(io.BytesIO(urllib.request.urlopen(URL.format(cx - half, cy - half, cx + half, cy + half, code, code, n, n), timeout=120).read()))
            break
        except urllib.error.HTTPError:
            if k == tries - 1:
                raise
            time.sleep(10)
    return np.asarray(img.convert("RGB"))


def sentinel2(item, cx, cy, half, code):
    """A Sentinel-2 L2A scene (Microsoft Planetary Computer) around a point of EPSG code, true colour at 10 m."""
    import planetary_computer
    import pystac_client
    from odc.geo.geobox import GeoBox
    from odc.stac import load
    cat = pystac_client.Client.open("https://planetarycomputer.microsoft.com/api/stac/v1", modifier=planetary_computer.sign_inplace)
    it = cat.get_collection("sentinel-2-l2a").get_item(item)
    ds = load([it], bands=["B04", "B03", "B02"], geobox=GeoBox.from_bbox((cx - half, cy - half, cx + half, cy + half), f"EPSG:{code}", resolution=10), resampling="cubic")
    off = 1000 if float(it.properties.get("s2:processing_baseline", "0")) >= 4 else 0
    rgb = np.dstack([ds[b].values[0].astype(float) for b in ("B04", "B03", "B02")]) - off
    return np.clip(rgb / 7000.0, 0, 1) ** 0.5


def landsat(cx, cy, half, code, first="2003-08-01", last="2006-09-30"):
    """The median of the clear pixels of every Landsat 5 and 7 Collection 2 L2 August-September scene of first-last over the box
    (Microsoft Planetary Computer), so Landsat 7's missing stripes and one scene's cloud or smoke drop out; true colour at 30 m
    drawn on a 10 m grid; (rgb, label)."""
    import planetary_computer
    import pystac_client
    from odc.geo.geobox import GeoBox
    from odc.stac import load
    from pyproj import Transformer
    lon0, lat0 = Transformer.from_crs(code, 4326, always_xy=True).transform(cx - half, cy - half)
    lon1, lat1 = Transformer.from_crs(code, 4326, always_xy=True).transform(cx + half, cy + half)
    cat = pystac_client.Client.open("https://planetarycomputer.microsoft.com/api/stac/v1", modifier=planetary_computer.sign_inplace)
    items = [i for i in cat.search(collections=["landsat-c2-l2"], bbox=[lon0, lat0, lon1, lat1], datetime=f"{first}/{last}",
                                   query={"eo:cloud_cover": {"lt": 60}, "platform": {"in": ["landsat-5", "landsat-7"]}}).items()
             if 8 <= int(i.properties["datetime"][5:7]) <= 9]
    box = GeoBox.from_bbox((cx - half, cy - half, cx + half, cy + half), f"EPSG:{code}", resolution=10)
    stack, used = [], []
    for it in items:
        ds = load([it], bands=["red", "green", "blue", "qa_pixel"], geobox=box, resampling="nearest")
        qa = ds["qa_pixel"].values[0].astype(int)
        raw = np.dstack([ds[b].values[0].astype(float) for b in ("red", "green", "blue")])
        data = ((qa & 1) == 0) & (raw > 0).all(axis=2)  # not fill, nor Landsat 7's missing stripes
        ok = data & ((qa & 0b11110) == 0)  # nor cloud, cirrus or shadow
        if ok.mean() < 0.3:
            continue
        rgb = raw * 0.0000275 - 0.2
        clear, seen = rgb.copy(), rgb.copy()
        clear[~ok], seen[~data] = np.nan, np.nan
        stack.append((clear, seen))
        used.append(it.properties["datetime"][:10])
    med = np.nanmedian(np.stack([c for c, _ in stack]), axis=0)
    med = np.where(np.isnan(med), np.nanmedian(np.stack([v for _, v in stack]), axis=0), med)  # ice the mask calls cloud in every scene
    med = np.where(np.isnan(med), np.nanmedian(med, axis=(0, 1)), med)
    print(f"  start composite of {len(used)} scenes: {', '.join(sorted(used))}", flush=True)
    years = sorted({d[:4] for d in used})
    return np.clip(med / 0.35, 0, 1) ** 0.6, f"Landsat Aug-Sep {years[0]}" + (f"-{years[-1][2:]}" if len(years) > 1 else "") + f", {len(used)} scenes"


def main():
    args = sys.argv[1:]
    start = "--start" in args
    args = [x for x in args if x != "--start"]
    out, names = args[0], args[1:] or ["wolverine", "gulkana"]
    if start:  # a start (Landsat, 2004-06) row over the end (Esri) row, a column per site, every site as Wolverine's and Gulkana's
        return before_after(out, names)
    panels = []
    for domain, title, gauge, term, centre, half, feats in (s for s in SITES if s[0] in names):
        if domain in SCENES:
            item, half2, centre2, feats2 = SCENES[domain]
            panels += [(domain, title, centre, half, feats, item, centre2, half2), (domain, "The lakes at the two glacier fronts", centre2, half2, feats2, None, None, None)]
        else:
            panels.append((domain, title, centre, half, feats, None, None, None))
    fig, axes = plt.subplots(1, len(panels), figsize=(6 * len(panels), 6.2), squeeze=False)
    for ax, letter, (domain, title, centre, half, feats, item, centre2, half2) in zip(axes[0], "abc", panels):
        c = load_config(os.path.join(HERE, "domains", f"{domain}.yaml"))
        code = epsg(domain)
        cx, cy = project(domain, *centre)
        ext = [-half / 1000, half / 1000, -half / 1000, half / 1000]
        ax.imshow(sentinel2(SCENES[domain][0], cx, cy, half, code) if domain in SCENES else esri(cx, cy, half, code), extent=ext)
        if centre2:  # the closer panel's area
            x2, y2 = project(domain, *centre2)
            ax.add_patch(plt.Rectangle(((x2 - half2 - cx) / 1000, (y2 - half2 - cy) / 1000), half2 / 500, half2 / 500, fill=False, ec="yellow", lw=1.4, ls="--", zorder=5))
        km = lambda lon, lat: tuple((v - o) / 1000 for v, o in zip(project(domain, lon, lat), (cx, cy)))
        glat, glon = (float(v) for v in c["pour_point"].split("/"))
        gx, gy = km(glon, glat)  # the pour point, where the NHD path ends
        nhd = os.path.join(c["project_dir"], "shapefiles", "nhd.gpkg")
        full = gpd.read_file(nhd, layer="reach").to_crs(code).geometry.iloc[0]
        mapped = gpd.read_file(nhd, layer="reach_mapped").to_crs(code).geometry.iloc[0]
        front = gpd.read_file(nhd, layer="terminus").to_crs(code).geometry.iloc[0]
        local = lambda g: ((np.array(g.xy[0]) - cx) / 1000, (np.array(g.xy[1]) - cy) / 1000)
        split = os.path.join(HERE, "domains", f"{domain}_grus.yaml")
        length = None if os.path.exists(split) else model_reach_length(c)
        if os.path.exists(split):  # a split domain's reaches, one per GRU, in place of the one from the ice front
            from add_stream_grus import reach_parts
            g = load_config(split)
            parts = [reach_parts(g, k) for k in range(1, len(g["grus"]) + 1)]
            named = "stream reach of each GRU ({} m; dashed: not on NHD)".format(", ".join(f"{x[0].length:.0f}" for x in parts))
            for _, on, off in parts:
                for geom, kw in ((on, dict(lw=3.0, label=named)), (off, dict(lw=3.0, ls=(0, (2.2, 0.9))))):
                    for q in getattr(geom, "geoms", [geom]):
                        if q.length > 0:
                            q = gpd.GeoSeries([q], crs=g["utm_crs"]).to_crs(code).iloc[0]
                            ax.plot(*local(q), color=NAVY, zorder=4, path_effects=LIGHT, **kw)
        if not os.path.exists(split):
            ax.plot(*local(full), color=NAVY, lw=3.0, ls=(0, (2.2, 0.9)), zorder=4, path_effects=LIGHT)
            ax.plot(*local(mapped), color=NAVY, lw=3.0, zorder=4, label=f"NHD stream, ice front to gauge, {full.length:.0f} m" + (f"\n(model reach {length:g} m; dashed: unmapped)" if length else " (dashed: unmapped)"))
        ax.plot(gx, gy, marker="^", ms=12, mfc="red", mec="white", mew=1.5, ls="none", zorder=6)
        ax.annotate("gauge", (gx, gy), xytext=(8, -14), textcoords="offset points", color="white", fontsize=10, weight="bold")
        fronts = [km(*q["reach"]["points"][0]) for q in g["grus"]] if os.path.exists(split) else [((front.x - cx) / 1000, (front.y - cy) / 1000)]
        for n, (tx, ty) in enumerate(fronts):
            if ext[0] < tx < ext[1] and ext[2] < ty < ext[3]:
                ax.plot(tx, ty, marker="o", ms=9, mfc="none", mec="yellow", mew=2, ls="none", zorder=6, label="recent ice front" if len(fronts) > 1 else None)
                if len(fronts) == 1:
                    ax.annotate("ice front", (tx, ty), xytext=(8, 6), textcoords="offset points", color="yellow", fontsize=10, weight="bold")
        for lab, lon, lat in feats:
            fx, fy = km(lon, lat)
            ax.annotate(lab, (fx, fy), color="white", fontsize=9, ha="center", va="center",
                        bbox=dict(boxstyle="round,pad=0.2", fc="black", alpha=0.35, lw=0))
        gx_frac = (gx - ext[0]) / (ext[1] - ext[0])
        x0, y0 = ext[0] + (0.05 if centre2 or gx_frac > 0.5 else 0.72) * (ext[1] - ext[0]), ext[2] + 0.06 * (ext[3] - ext[2])  # the corner away from the gauge
        ax.plot([x0, x0 + 0.5], [y0, y0], color="white", lw=3)
        ax.text(x0 + 0.25, y0 + 0.03 * (ext[3] - ext[2]), "500 m", color="white", ha="center", fontsize=9)
        ax.text(0.02, 0.98, f"({letter})", transform=ax.transAxes, ha="left", va="top", fontsize=13, fontweight="bold",
                bbox=dict(fc="white", ec="none", alpha=0.85, pad=2))
        ax.set_xlim(ext[0], ext[1])
        ax.set_ylim(ext[2], ext[3])
        ax.set_title(title, fontsize=10)
        ax.set_xticks([])
        ax.set_yticks([])
        handles, labels = ax.get_legend_handles_labels()
        uniq = dict(zip(labels, handles))
        if domain in SCENES:  # under the closer panel's partner, off the glacier
            if centre2:
                ax.legend(uniq.values(), uniq.keys(), loc="upper left", bbox_to_anchor=(0, -0.01), ncol=2, fontsize=8, frameon=False, labelcolor="black")
        else:
            ax.legend(uniq.values(), uniq.keys(), loc="upper right", fontsize=8, framealpha=0.85)
    fig.tight_layout()
    fig.savefig(out, dpi=200, bbox_inches="tight" if any(p[0] in SCENES for p in panels) else None, pad_inches=0.05)
    print("wrote", out)


def before_after(out, names):
    """Each site's start (a Landsat August-September composite of 2003-06) above its end (Esri), with its stream path, gauge and recent ice front."""
    sites = [s for s in SITES if s[0] in names]
    if len(sites) == 1:  # one site: start and end side by side
        fig, row = plt.subplots(1, 2, figsize=(11.2, 6.0))
        axes = np.array(row).reshape(2, 1)
    else:
        fig, axes = plt.subplots(2, len(sites), figsize=(5.6 * len(sites), 11.4), squeeze=False)
    for j, (domain, title, gauge, term, centre, half, feats) in enumerate(sites):
        c = load_config(os.path.join(HERE, "domains", f"{domain}.yaml"))
        code = epsg(domain)
        cx, cy = project(domain, *centre)
        ext = [-half / 1000, half / 1000, -half / 1000, half / 1000]
        km = lambda lon, lat: tuple((v - o) / 1000 for v, o in zip(project(domain, lon, lat), (cx, cy)))
        local = lambda g: ((np.array(g.xy[0]) - cx) / 1000, (np.array(g.xy[1]) - cy) / 1000)
        glat, glon = (float(v) for v in c["pour_point"].split("/"))
        gx, gy = km(glon, glat)
        nhd = os.path.join(c["project_dir"], "shapefiles", "nhd.gpkg")
        split = os.path.join(HERE, "domains", f"{domain}_grus.yaml")
        if os.path.exists(split):
            from add_stream_grus import reach_parts
            g = load_config(split)
            lines = [gpd.GeoSeries([q], crs=g["utm_crs"]).to_crs(code).iloc[0] for k in range(1, len(g["grus"]) + 1)
                     for part in reach_parts(g, k)[1:2] for q in getattr(part, "geoms", [part]) if q.length > 0]
            fronts = [km(*q["reach"]["points"][0]) for q in g["grus"]]
        elif domain in RGI_EDGE:  # the NHD streams in the panel, and the glacier's RGI outline
            from shapely.geometry import box
            frame = box(cx - half, cy - half, cx + half, cy + half)
            fl = gpd.read_file(nhd, layer="flowlines").to_crs(code)
            fl = fl[fl.gnis_name.notna() & fl.intersects(frame)]
            lines = [q for g_ in fl.geometry.intersection(frame) for q in getattr(g_, "geoms", [g_]) if q.length > 0]
            fronts = []
            rgi = gpd.read_file(os.path.join(HERE, "data/external/RGI_data/nsidc0770_01.rgi60.Alaska/01_rgi60_Alaska.shp"),
                                bbox=tuple(Transformer.from_crs(code, 4326, always_xy=True).transform(cx - half, cy - half))
                                + tuple(Transformer.from_crs(code, 4326, always_xy=True).transform(cx + half, cy + half)))
            edge = rgi[rgi.RGIId == RGI_EDGE[domain]].to_crs(code).geometry.iloc[0].intersection(frame).boundary
            from add_stream_grus import gru_line  # the glacier GRU's model reach, from its front, dashed
            model = [gpd.GeoSeries([gru_line(c, k)], crs=c["utm_crs"]).to_crs(code).iloc[0] for k, g in enumerate(c["grus"], start=1) if g.get("reach")]
        else:
            lines = [gpd.read_file(nhd, layer="reach_mapped").to_crs(code).geometry.iloc[0]]
            f = gpd.read_file(nhd, layer="terminus").to_crs(code).geometry.iloc[0]
            fronts = [((f.x - cx) / 1000, (f.y - cy) / 1000)]
        start_img, start_date = landsat(cx, cy, half, code)
        if domain in END_SCENES:
            end_img, end_date = sentinel2(END_SCENES[domain][0], cx, cy, half, code), END_SCENES[domain][1]
        else:
            end_img, end_date = esri(cx, cy, half, code), ESRI_DATES.get(domain, "Esri World Imagery")
        for i, (img, when) in enumerate(((start_img, start_date), (end_img, end_date))):
            ax = axes[i, j]
            ax.imshow(img, extent=ext)
            for q in lines:
                ax.plot(*local(q), color=NAVY, lw=2.2, zorder=4, path_effects=LIGHT)
            if ext[0] < gx < ext[1] and ext[2] < gy < ext[3]:
                ax.plot(gx, gy, marker="^", ms=11, mfc="red", mec="white", mew=1.5, ls="none", zorder=6)
            if domain in RGI_EDGE:
                for q in getattr(edge, "geoms", [edge]):
                    ax.plot(*local(q), color="yellow", lw=1.4, ls="--", zorder=5)
                for q in model:
                    ax.plot(*local(q), color=NAVY, lw=2.4, ls=(0, (2.2, 0.9)), zorder=5, path_effects=LIGHT)
            for tx, ty in fronts:
                if ext[0] < tx < ext[1] and ext[2] < ty < ext[3]:
                    ax.plot(tx, ty, marker="o", ms=8, mfc="none", mec="yellow", mew=2, ls="none", zorder=6)
            if i == 1:
                for lab, lon, lat in feats:
                    fx, fy = km(lon, lat)
                    if ext[0] < fx < ext[1] and ext[2] < fy < ext[3]:
                        ax.annotate(lab, (fx, fy), color="white", fontsize=8, ha="center", va="center",
                                    bbox=dict(boxstyle="round,pad=0.2", fc="black", alpha=0.35, lw=0))
            corners = [ext[0] + f * (ext[1] - ext[0]) for f in (0.05, 0.68)]  # the bottom corner clearest of the gauge and the ice fronts
            y0b = ext[2] + 0.06 * (ext[3] - ext[2])
            x0 = max(corners, key=lambda x: min(np.hypot(x + 0.25 - px, y0b - py) for px, py in [(gx, gy)] + list(fronts)))
            y0 = ext[2] + 0.06 * (ext[3] - ext[2])
            ax.add_patch(plt.Rectangle((x0 - 0.06, y0 - 0.025 * (ext[3] - ext[2])), 0.62, 0.085 * (ext[3] - ext[2]), fc="black", alpha=0.4, ec="none", zorder=5))
            ax.plot([x0, x0 + 0.5], [y0, y0], color="white", lw=3, zorder=6)
            ax.text(x0 + 0.25, y0 + 0.03 * (ext[3] - ext[2]), "500 m", color="white", ha="center", fontsize=9, zorder=6)
            ax.text(0.02, 0.98, f"({'abcdefgh'[i * len(sites) + j]})", transform=ax.transAxes, ha="left", va="top", fontsize=12, fontweight="bold",
                    bbox=dict(fc="white", ec="none", alpha=0.85, pad=2))
            ax.set_title(f"{title.split(' and ')[0]}, {when}", fontsize=10)
            ax.set_xlim(ext[0], ext[1]); ax.set_ylim(ext[2], ext[3]); ax.set_xticks([]); ax.set_yticks([])
    handles = [plt.Line2D([], [], color=NAVY, lw=2.2, label="NHD stream"), plt.Line2D([], [], marker="^", ls="none", mfc="red", mec="white", ms=9, label="gauge"),
               plt.Line2D([], [], marker="o", ls="none", mfc="none", mec="yellow", mew=2, ms=8, label="recent ice front (ArcticDEM)")]
    if any(s[0] in RGI_EDGE for s in sites):
        handles = handles[:1] + [plt.Line2D([], [], color=NAVY, lw=2.4, ls=(0, (2.2, 0.9)), label="model reach from the front (not on NHD)"),
                                 plt.Line2D([], [], color="yellow", lw=1.4, ls="--", label="glacier outline (RGI 6.0, 2000s)")]
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=9, frameon=False, bbox_to_anchor=(0.5, -0.005))
    fig.tight_layout(rect=(0, 0.025, 1, 1))
    fig.savefig(out, dpi=200, pad_inches=0.05)
    print("wrote", out)


if __name__ == "__main__":
    main()
