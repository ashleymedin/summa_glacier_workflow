"""Jarrett (1984) n = 0.39 S^0.38 R^-0.16 (high-gradient streams, S 0.002-0.04, R 0.15-2.1 m) against the Manning n backed
out of USGS open-water measurements since 2000 at each gauge, with S the case's outlet-reach slope and R = A/W."""
import json, numpy as np, pandas as pd, xarray as xr
D = '../../../data/external/usgs_measurements'; R = '../../../runs'
cases = {'15564879': ('Slate', 'slate_stream_org_ir'), '15236900': ('Wolverine', 'wolverine_general_stream'),
         '15478040': ('Gulkana (Phelan)', 'gulkana_general_stream'), '15052000': ('Lemon', 'lemon_stream_grus')}
for s, (name, case) in cases.items():
    t = xr.open_dataset(f'{R}/{case}/topology.nc'); S = float(t.slope.values[int(np.where(t.downSegId.values <= 0)[0][0])])
    d = pd.DataFrame([f['properties'] for f in json.load(open(f'{D}/ch_{s}.json'))['features']])
    for k, c in (('Q', 0.0283168), ('W', 0.3048), ('A', 0.092903), ('V', 0.3048)):
        d[k] = pd.to_numeric(d['channel_' + {'Q': 'flow', 'W': 'width', 'A': 'area', 'V': 'velocity'}[k]], errors='coerce') * c
    d = d[(d.Q > 0) & (d.W > 0) & (d.A > 0) & (d.V > 0) & (d.measurement_type != 'Ice') & (pd.to_datetime(d.time).dt.year >= 2000)]
    d['R'] = d.A / d.W; d['n_obs'] = d.R**(2/3) * np.sqrt(S) / d.V; d['n_J'] = 0.39 * S**0.38 * d.R**-0.16
    d['V_J'] = d.R**(2/3) * np.sqrt(S) / d.n_J
    big = d[d.Q >= d.Q.median()]
    print(f'{name:17s} S {S:.4f}: n_obs median {d.n_obs.median():.3f} (Q >= median {big.n_obs.median():.3f}), '
          f'Jarrett {d.n_J.median():.3f}; velocity obs {d.V.median():.2f}, Jarrett {d.V_J.median():.2f} m/s'
          + ('   [S outside 0.002-0.04]' if S > 0.04 else ''))
