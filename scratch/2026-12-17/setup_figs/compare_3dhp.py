"""3DHP against the NHD inside each basin: flowline length by kind, waterbody connectors and the waterbodies they run through."""
import glob, os, sys
import geopandas as gpd
sys.path.insert(0, os.getcwd())
from domain_config import load_config
for y in ['wolverine', 'gulkana', 'lemon_creek_grus', 'slate_creek', 'salcha', 'matanuska']:
    c = load_config(f'domains/{y}.yaml'); p = c['project_dir']; crs = c['utm_crs']
    f3 = f'{p}/shapefiles/3dhp.gpkg'
    if not os.path.exists(f3):
        print(y, 'no 3dhp.gpkg yet'); continue
    b = gpd.read_file(glob.glob(f'{p}/shapefiles/river_basins/*.shp')[0]).to_crs(crs).union_all()
    fl = gpd.clip(gpd.read_file(f3, layer='flowlines').to_crs(crs), b)
    import fiona
    wb = gpd.clip(gpd.read_file(f3, layer='waterbodies').to_crs(crs), b) if 'waterbodies' in fiona.listlayers(f3) else \
        gpd.GeoDataFrame({'id3dhp': [], 'featuretypelabel': [], 'gnis_name': []}, geometry=[], crs=crs)
    nf = gpd.clip(gpd.read_file(f'{p}/shapefiles/nhd.gpkg', layer='flowlines').to_crs(crs), b)
    kinds = fl.groupby('featuretypelabel').geometry.apply(lambda g: round(g.length.sum() / 1000, 1)).to_dict()
    conn = fl[fl.featuretypelabel == 'Waterbody Connector']
    through = wb.set_index('id3dhp').reindex(conn.waterbodyid3dhp.dropna().unique()) if len(wb) else wb
    wkind = {} if wb.empty else wb.groupby('featuretypelabel').geometry.apply(lambda g: (len(g), round(g.area.sum() / 1e6, 2))).to_dict()
    print(f"== {y}: 3DHP flowlines {fl.length.sum() / 1000:.0f} km (NHD {nf.length.sum() / 1000:.0f} km), by kind (km) {kinds}")
    print(f"   waterbodies (count, km2) {wkind}")
    print(f"   {len(conn)} waterbody connectors, {conn.length.sum() / 1000:.1f} km, through {through.featuretypelabel.value_counts().to_dict()}; "
          f"named rivers as waterbodies: {sorted(set(wb[wb.featuretypelabel == 'River'].gnis_name.dropna()))}")
    print(f"   work units {fl.workunitid.value_counts().to_dict()}")
