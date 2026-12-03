"""Basin water balance on each forcing: WY2006-21 mean basin precipitation (before SUMMA's multipliers) against gauge runoff, for the three glacier basins."""
import glob, sys, pandas as pd, xarray as xr
W = '/Users/amedin/Research/SummaSundials/summa_glacier_workflow'
B = {'Wolverine': ('wolverine_general', '15236900'), 'Gulkana': ('gulkana_general', '15478040'), 'LemonCreek': ('lemon_general_grus', '15052000')}
wy = lambda t: t.dt.year + (t.dt.month >= 10)
for basin, (case, gauge) in B.items():
    att = xr.open_dataset(f'{W}/runs/{case}/summa_inputs/attributes.nc'); area = att.HRUarea.values
    d = open(f'{W}/runs/{case}/forcing_path.txt').read().strip()
    out = {}
    for name, path in (('raw', d), ('corrected', d.replace('_general_grus', '_grus').replace('_general', '') + '/station_corrected')):
        f = sorted(glob.glob(f'{path}/*_2*.nc'))
        if not f: continue
        p = xr.open_mfdataset(f, combine='by_coords').pptrate.sel(time=slice('2005-10-01', '2021-09-30')).load()
        out[name] = float(((p * 3600).groupby(wy(p.time)).sum('time') * area).sum('hru').mean() / area.sum())
    q = xr.open_dataset(f'{W}/data/domain_{basin}/observations/calibration/USGS_{gauge}_daily_flow.nc').q_obs.to_series().loc['2005-10-01':'2021-09-30']
    m = q.dropna().groupby(q.dropna().index.month).mean().reindex(range(1, 13)).fillna(0.3)   # monthly means; Wolverine's gauge runs Apr-Nov, its winter taken as 0.3 m3 s-1
    out['Q'] = float((m * pd.Series([31, 28.25, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31], index=range(1, 13))).sum() * 86400 / area.sum() * 1e3)
    print(basin, f'{area.sum() / 1e6:.1f} km2', {k: round(v) for k, v in out.items()}, flush=True)
