"""Width exponent b (W ~ Q^b, open water) at interior Alaska gauges near the Salcha, as scratch/2026-12-21/breakup_cases/fit_b.py:
since 2000 where there are 15 measurements, and all years. Run from this folder; downloads missing measurement files."""
import json, os, urllib.request, numpy as np, pandas as pd
D = '../../../data/external/usgs_measurements'
S = {'15484000': 'Salcha', '15477740': 'Goodpaster', '15493000': 'Chena Two Rivers', '15493400': 'Chena Hunts Ck', '15493700': 'Chena Moose Ck Dam',
     '15514000': 'Chena Fairbanks', '15511000': 'Little Chena', '15534800': 'Chatanika ab Poker', '15538000': 'Chatanika nr Chatanika',
     '15348000': 'Fortymile', '15408000': 'Birch Circle Spr', '15446000': 'Birch nr Circle', '15452100': 'Beaver'}
def fit(x):
    if len(x) < 15: return f'{"-":>24s} n={len(x):3d}'
    lq, lw = np.log(x.Q), np.log(x.W); b, a = np.polyfit(lq, lw, 1); r = lw - a - b * lq
    return f'b={b:.2f} +- {1.96 * r.std(ddof=2) / np.sqrt(((lq - lq.mean())**2).sum()):.2f} n={len(x):3d} W(50)={np.exp(a) * 50**b:4.0f} m'
for s, n in S.items():
    p = f'{D}/ch_{s}.json'
    if not os.path.exists(p):
        urllib.request.urlretrieve(f'https://api.waterdata.usgs.gov/ogcapi/v0/collections/channel-measurements/items?monitoring_location_id=USGS-{s}&limit=10000&f=json', p)
    d = pd.DataFrame([f['properties'] for f in json.load(open(p))['features']])
    if d.empty: print(f'{n:24s} no measurements'); continue
    d['Q'] = pd.to_numeric(d.channel_flow, errors='coerce') * 0.0283168; d['W'] = pd.to_numeric(d.channel_width, errors='coerce') * 0.3048
    d['t'] = pd.to_datetime(d.time, utc=True); d = d[(d.Q > 0) & (d.W > 0) & (d.measurement_type != 'Ice') & d.t.dt.month.between(5, 9)]
    print(f'{n:24s} since 2000: {fit(d[d.t.dt.year >= 2000])} | all: {fit(d)}  Q {d.Q.min():.1f}-{d.Q.max():.0f}')
