"""precipMultip pair test: each round-11 case's calibration_r11 front against its <case>_pm twin (scores, upland multiplier, balanced trial)."""
import csv, os, sys
import netCDF4 as nc4, numpy as np
R = '/Users/amedin/Research/SummaSundials/summa_glacier_workflow/runs'
CASES = sys.argv[1:] or ['wolverine_general', 'gulkana_general', 'wolverine_added_10b', 'gulkana_added_10b']


def front(case):
    """Evaluated front rows, the upland multiplier of each, and the balanced member (best discharge within 5% of the front's best glacier score)."""
    rows = list(csv.DictReader(open(f'{R}/{case}/calibration_r11_evaluation/evaluation.csv')))
    cols = list(rows[0])[1:]
    ds = nc4.Dataset(f'{R}/{case}/calibration_r11/output/{case}_run0001_calibration.nc')
    name = 'precipMultip@upland' if 'precipMultip@upland' in ds.variables else 'frozenPrecipMultip@upland'
    v = ds[name]; m = np.asarray(v[:]); lo, hi = v.lower_bound, v.upper_bound
    q = np.array([float(r[cols[0]]) for r in rows]); g = np.array([float(r[cols[1]]) for r in rows])
    bal = int(rows[int(np.argmax(np.where(g <= 1.05 * g.min(), q, -np.inf)))]['sample'])
    pop = np.asarray(ds['population'][-1]).ravel()
    return rows, cols, name, m, (lo, hi), bal, m[pop - 1] if pop.min() >= 1 else m[pop]


for c in CASES:
    if not os.path.exists(f'{R}/{c}_pm/calibration_r11_evaluation/evaluation.csv'):
        print(f'== {c}: _pm not evaluated yet\n'); continue
    print(f'== {c}')
    for k in (c, f'{c}_pm'):
        rows, cols, name, m, (lo, hi), bal, last = front(k)
        print(f'  {k}  ({name}, bounds {lo:g}-{hi:g}; last generation {last.min():.2f}-{last.max():.2f})')
        print(f'    {"trial":>6} {"cal Q":>6} {"cal " + cols[1][4:]:>18} {"eval Q":>7} {"eval " + cols[3][5:]:>19} {"mult":>6}')
        for r in sorted(rows, key=lambda r: -float(r[cols[0]])):
            s = int(r['sample'])
            print(f'    {s:6d} {float(r[cols[0]]):6.3f} {float(r[cols[1]]):18.1f} {float(r[cols[2]]):7.3f} {float(r[cols[3]]):19.1f} {m[s - 1]:6.2f}'
                  + ('  balanced' if s == bal else ''))
    print()
