"""b from s2_width.csv against the Salcha gauge's daily flow; one value a day and reach (the clearest scene), 95% ranges by bootstrap."""
import json, numpy as np, pandas as pd
import sys, os; sys.path.insert(0, '../../..')
from acquire_streamflow import fetch_usgs
q = {d.isoformat(): v for d, v in fetch_usgs('15484000', '2016-05-01', '2026-10-01').items()}
d = pd.read_csv('s2_width.csv').sort_values('bad').drop_duplicates(['reach', 'date']); d['q'] = d.date.map(q); d = d[d.q > 0].copy(); d['m'] = d.date.str[5:7].astype(int)
rng = np.random.default_rng(1)
def fit(x, c):
    lq, lw = np.log(x.q.values), np.log(x[c].values); b = np.polyfit(lq, lw, 1)
    s = [np.polyfit(lq[i], lw[i], 1)[0] for i in rng.integers(0, len(x), (2000, len(x)))]
    return f'b={b[0]:.2f} ({np.percentile(s, 2.5):.2f} to {np.percentile(s, 97.5):.2f}) W(51.5)={np.exp(np.polyval(b, np.log(51.5))):.0f} m r={np.corrcoef(lq, lw)[0, 1]:.2f}'
for r, g in d.groupby('reach'):
    print(f'reach {r}: {len(g)} days, flow {g.q.min():.0f}-{g.q.max():.0f} m3/s')
    for c in ('w_ndwi0', 'w_ndwi02', 'w_mix'):
        print('  ', c, fit(g, c), '| Jun-Aug', fit(g[g.m.between(6, 8)], c), '| flow 25+', fit(g[g.q >= 25], c))
print(d.sort_values(['reach', 'q'])[['reach', 'date', 'q', 'bad', 'w_ndwi0', 'w_ndwi02', 'w_mix']].to_string())
