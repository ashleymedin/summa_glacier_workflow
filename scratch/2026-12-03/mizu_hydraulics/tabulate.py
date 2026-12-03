"""Monthly reach hydraulics from a Slate stream run: depth, velocity, Manning normal depth, reach volume."""
import sys, numpy as np, xarray as xr
run = sys.argv[1]; n = float(sys.argv[2]) if len(sys.argv) > 2 else 0.01
year = sys.argv[3] if len(sys.argv) > 3 else '2009-10-01/2010-09-30'
topo = xr.open_dataset('/Users/amedin/Research/SummaSundials/summa_glacier_workflow/runs/slate_stream_org_ir/topology.nc')
L = topo.length.values; S = topo.slope.values
tot = np.array([topo.area[0], topo.area[1], topo.area.sum()]).astype(float)
W = 0.00101355*np.sqrt(tot)
ds = xr.open_dataset(run)
names = ['Myrtle', 'Upper Slate', 'Lower Slate']
d = ds.scalarStreamDepth_mean
# the stream HRU/dom of each GRU is where the depth is ever non-zero
mask = (d.where(d > -9000).fillna(0) != 0).any("time")
t0, t1 = year.split('/')
sel = ds.sel(time=slice(t0, t1))
out = []
for g in range(3):
    hd = np.argwhere(mask.values)
    idx = [tuple(x) for x in hd]
    h, k = idx[g]
    v = lambda name: sel[name].isel(hru=h, dom=k).to_series()
    df = {'depth': v('scalarStreamDepth_mean'), 'vel': v('scalarStreamVelocity_mean'),
          'wet': v('scalarStreamWetFrac_mean'), 'Q': v('scalarStreamOutflow_mean')}
    import pandas as pd
    df = pd.DataFrame(df)
    w = W[g]*df.wet
    df['yN'] = (n*df.Q.clip(lower=0)/(w*np.sqrt(S[g])))**0.6   # wide rectangle; close enough for w >> y
    df['vol'] = df.depth*L[g]*w/1e3
    df['res_h'] = L[g]/df.vel.replace(0, np.nan)/3600
    m = df.resample('MS').mean()
    m.index = m.index.strftime('%b')
    print(f'\n{names[g]}  (hru {h}, dom {k}, W {W[g]:.1f} m, L {L[g]/1e3:.1f} km, S {S[g]:.4f})')
    print(m[['Q', 'wet', 'depth', 'yN', 'vel', 'vol', 'res_h']].round(3).to_string(
        header=['Q m3/s', 'wetFrac', 'depth m', 'yNorm m', 'vel m/s', 'vol 1e3m3', 'resid h']))
