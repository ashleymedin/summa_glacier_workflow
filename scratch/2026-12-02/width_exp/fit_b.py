"""At-a-station width exponent b (W ~ Q^b) from USGS channel measurements at each gauge, by measurement type; the last block,
open water since 2000, gives each case's width_exp. Data (data/external/usgs_measurements/ch_<site>.json):
    curl "https://api.waterdata.usgs.gov/ogcapi/v0/collections/channel-measurements/items?monitoring_location_id=USGS-<site>&limit=10000&f=json"
"""
import json, sys, numpy as np, pandas as pd
D = '../../../data/external/usgs_measurements'
names = {'15236900': 'Wolverine', '15478040': 'Gulkana (Phelan)', '15052000': 'Lemon', '15564879': 'Slate'}
for s, n in names.items():
    rows = [f['properties'] for f in json.load(open(f'{D}/ch_{s}.json'))['features']]
    d = pd.DataFrame(rows)
    d['Q'] = pd.to_numeric(d.channel_flow, errors='coerce') * 0.0283168
    d['W'] = pd.to_numeric(d.channel_width, errors='coerce') * 0.3048
    d['A'] = pd.to_numeric(d.channel_area, errors='coerce') * 0.092903
    d['t'] = pd.to_datetime(d.time)
    d = d[(d.Q > 0) & (d.W > 0)]
    def fit(x):
        if len(x) < 8: return None
        b, a = np.polyfit(np.log(x.Q), np.log(x.W), 1)
        r = np.corrcoef(np.log(x.Q), np.log(x.W))[0, 1]
        return b, np.exp(a), r, len(x)
    out = [('all', fit(d)), ('since 2000', fit(d[d.t.dt.year >= 2000]))]
    for m, g in d.groupby('measurement_type'): out.append((m, fit(g)))
    print(f'{n} ({s}): n={len(d)}, Q {d.Q.min():.2f}-{d.Q.max():.1f} m3/s, W {d.W.min():.1f}-{d.W.max():.1f} m, years {d.t.dt.year.min()}-{d.t.dt.year.max()}')
    for k, f in out:
        if f: print(f'   {k:28s} b={f[0]:.2f}  W(1 m3/s)={f[1]:.1f} m  r={f[2]:.2f}  n={f[3]}')
    # depth exponent f from A/W
    x = d[d.A > 0]; fd = np.polyfit(np.log(x.Q), np.log(x.A / x.W), 1)[0]; print(f'   depth exponent f={fd:.2f}, velocity m={1-fd-fit(x)[0]:.2f}')
print('\nOpen water (no ice measurements), since 2000:')
for s, n in names.items():
    d = pd.DataFrame([f['properties'] for f in json.load(open(f'{D}/ch_{s}.json'))['features']])
    d['Q'] = pd.to_numeric(d.channel_flow, errors='coerce') * 0.0283168; d['W'] = pd.to_numeric(d.channel_width, errors='coerce') * 0.3048
    d = d[(d.Q > 0) & (d.W > 0) & (d.measurement_type != 'Ice') & (pd.to_datetime(d.time).dt.year >= 2000)]
    b, a = np.polyfit(np.log(d.Q), np.log(d.W), 1); res = np.log(d.W) - (a + b * np.log(d.Q))
    se = res.std(ddof=2) / np.sqrt(((np.log(d.Q) - np.log(d.Q).mean())**2).sum())
    print(f'  {n:18s} b={b:.2f} +- {1.96*se:.2f} (95%)  n={len(d)}')

print('\nWidth at the mean flow from the same fit (m): the gauge section, not the reach')
QM = {'15236900': 5.28, '15478040': 2.34, '15052000': 5.39, '15564879': 2.29}
for s, n in names.items():
    d = pd.DataFrame([f['properties'] for f in json.load(open(f'{D}/ch_{s}.json'))['features']])
    d['Q'] = pd.to_numeric(d.channel_flow, errors='coerce') * 0.0283168; d['W'] = pd.to_numeric(d.channel_width, errors='coerce') * 0.3048
    d = d[(d.Q > 0) & (d.W > 0) & (d.measurement_type != 'Ice') & (pd.to_datetime(d.time).dt.year >= 2000)]
    b, a = np.polyfit(np.log(d.Q), np.log(d.W), 1)
    print(f'  {n:18s} W({QM[s]} m3/s) = {np.exp(a) * QM[s] ** b:.1f} m')
