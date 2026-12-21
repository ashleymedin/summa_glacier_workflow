"""Width exponent b (open water since 2000), width at the mean flow and ref_runoff for the Salcha and Matanuska gauges,
as scratch/2026-12-02/width_exp/fit_b.py. Run from this folder."""
import json, numpy as np, pandas as pd, xarray as xr
D = '../../../data'
for s, n, dom, km2 in [('15484000', 'Salcha', 'Salcha', 5698.), ('15284000', 'Matanuska', 'Matanuska', 5361.)]:
    d = pd.DataFrame([f['properties'] for f in json.load(open(f'{D}/external/usgs_measurements/ch_{s}.json'))['features']])
    d['Q'] = pd.to_numeric(d.channel_flow, errors='coerce') * 0.0283168; d['W'] = pd.to_numeric(d.channel_width, errors='coerce') * 0.3048
    d['t'] = pd.to_datetime(d.time)
    print(f'{n}: {len(d)} measurements, types {d.measurement_type.value_counts().to_dict()}')
    d = d[(d.Q > 0) & (d.W > 0) & (d.measurement_type != 'Ice') & (d.t.dt.year >= 2000)]
    b, a = np.polyfit(np.log(d.Q), np.log(d.W), 1); res = np.log(d.W) - (a + b * np.log(d.Q))
    se = res.std(ddof=2) / np.sqrt(((np.log(d.Q) - np.log(d.Q).mean())**2).sum())
    q = xr.open_dataset(f'{D}/domain_{dom}/observations/calibration/USGS_{s}_daily_flow.nc')
    v = q.q_obs.sel(time=slice('2004-10-01', '2026-09-30')).to_series().dropna()
    print(f'  open water since 2000: b={b:.2f} +- {1.96*se:.2f} (95%), n={len(d)}, Q {d.Q.min():.1f}-{d.Q.max():.0f} m3/s')
    print(f'  daily flow var q_obs [{q.q_obs.attrs.get("units")}], WY2005-26 mean {v.mean():.1f} over {len(v)} days')
    print(f'  ref_runoff = {v.mean() / (km2 * 1e6):.4g} m s-1 (USGS area {km2} km2), W(mean Q) = {np.exp(a) * v.mean() ** b:.0f} m')
