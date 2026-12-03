"""Manning n at each stream gauge from USGS open-water channel measurements since 2000: n = R^(2/3) S^(1/2) / V,
with R = A/W (wide channel) and S the slope of the case's outlet reach. Also depth and velocity by flow class."""
import json, numpy as np, pandas as pd, xarray as xr
D = '../../../data/external/usgs_measurements'
R = '../../../runs'
cases = {'15564879': ('Slate', 'slate_stream_org_ir'), '15236900': ('Wolverine', 'wolverine_general_stream'),
         '15478040': ('Gulkana (Phelan)', 'gulkana_general_stream'), '15052000': ('Lemon', 'lemon_stream_grus')}
for s, (name, case) in cases.items():
    t = xr.open_dataset(f'{R}/{case}/topology.nc')
    out = int(np.where(t.downSegId.values <= 0)[0][0]); S = float(t.slope.values[out])
    d = pd.DataFrame([f['properties'] for f in json.load(open(f'{D}/ch_{s}.json'))['features']])
    d['Q'] = pd.to_numeric(d.channel_flow, errors='coerce') * 0.0283168
    d['W'] = pd.to_numeric(d.channel_width, errors='coerce') * 0.3048
    d['A'] = pd.to_numeric(d.channel_area, errors='coerce') * 0.092903
    d['V'] = pd.to_numeric(d.channel_velocity, errors='coerce') * 0.3048
    d = d[(d.Q > 0) & (d.W > 0) & (d.A > 0) & (d.V > 0) & (d.measurement_type != 'Ice') & (pd.to_datetime(d.time).dt.year >= 2000)]
    d['y'] = d.A / d.W
    d['n'] = d.y**(2/3) * np.sqrt(S) / d.V
    d['Qc'] = pd.cut(d.Q, [0, 0.5, 1, 2, 5, 10, 100])
    print(f'\n{name} gauge {s}: outlet reach slope {S:.4f}, {len(d)} open-water measurements, median n {d.n.median():.3f} '
          f'(IQR {d.n.quantile(.25):.3f}-{d.n.quantile(.75):.3f})')
    print(d.groupby('Qc', observed=True)[['Q', 'W', 'y', 'V', 'n']].median().round(3).assign(count=d.groupby('Qc', observed=True).size()).to_string())
