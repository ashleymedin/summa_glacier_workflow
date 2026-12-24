#!/usr/bin/env python3
"""Glacier snowfall ratios fitted from each stake's fall visit (now) and from the summer surface (USGS's glacier-wide minimum date), snowfall only and with rain kept: stake_dates.py gulkana|wolverine"""
import glob, os, re, sys
import netCDF4 as nc, numpy as np, pandas as pd
W = os.path.abspath(__file__).rsplit("/scratch/", 1)[0]; sys.path.insert(0, W); import correct_forcing_to_station as cf  # noqa: E401,E702
b = sys.argv[1]; B = b.capitalize(); S = f"{W}/data/domain_{B}"; I = f"{W}/runs/{b}_added_10b/summa_inputs/"; lo = 800
L = open(f"{S}/forcing/SUMMA_input/station_corrected/corrections.csv").read().split("\n"); row = lambda k: [float(x or "nan") for x in [x for x in L if x.startswith(k)][0].split(",")[1:]]  # noqa: E731
now, G = np.array(row("frozenPrecipMultip_glacier")), row("precipElevGrad_per_m")[0]
q = open(I + "localParamInfo.txt").read(); par = lambda k: float(re.search(rf"^\s*{k}\s*\|\s*([-\d.dDeE+]+)", q, re.M)[1].lower().replace("d", "e"))  # noqa: E731
with nc.Dataset(I + "attributes.nc") as d: z = np.array(d["elevation"][:]).ravel()
with nc.Dataset(I + "coldState.nc") as d:
    ty, el, ar = (np.array(d[k][:]).squeeze() for k in ("domType", "DOMelev", "DOMarea")); ax = 0 if ty.shape[0] == len(z) else 1
    ty, el, ar = (x if ax == 0 else x.T for x in (ty, el, ar))
dom = [(h, el[h, k], ar[h, k]) for h, k in zip(*np.nonzero(np.isin(ty, (2, 3)))) if ar[h, k] > 0]; print(b, "HRU elev", z.round(), "glacier domains (hru, elev, km2)", [(int(h) + 1, round(float(e)), round(float(a / 1e6), 2)) for h, e, a in dom], "ratios now", now, "gradient", G)
def rd(f):
    with nc.Dataset(f) as d: return pd.DatetimeIndex(pd.to_datetime([str(x) for x in nc.num2date(d["time"][:], d["time"].units)], format="mixed")).round("h"), [np.ma.filled(d[k][:].astype(float), np.nan) for k in ("airtemp", "spechum", "airpres", "pptrate")]
R = [rd(f) for f in sorted(glob.glob(f"{S}/forcing/SUMMA_input/station_corrected/*.nc"))]; T = R[0][0].append([x[0] for x in R[1:]]); ta, qa, pa, pr = (np.concatenate([x[1][i] for x in R]) for i in range(4))
def snow(m, j, e):
    P = np.maximum(pr[m, j], 0) * 3600; fr = cf.snow_fraction(ta[m, j] - par("tempLapseRate") * (e - z[j]), qa[m, j], pa[m, j], par("tempCritRain"), par("tempRangeTimestep")); k = 1 + G * (e - z[j]); return (P * fr).sum() * k, (P * (1 - fr)).sum() * k
r = pd.read_csv(f"{S}/observations/storage/mass_balance/Input_{B}_Glaciological_Data.csv"); r.columns = [c.lower() for c in r.columns]; o = pd.read_csv(glob.glob(f"{S}/observations/storage/mass_balance/Output_*calibrated.csv")[0]).set_index("Year")
fall = {(int(a.year), a.site_name): a.fall_date for a in r.itertuples()}; D = []
for a in r[(r.year >= 2005) & (r.elevation >= lo) & r.bw.notna()].itertuples():
    f0 = fall.get((a.year - 1, a.site_name)); v = pd.Timestamp(f0) if isinstance(f0, str) else pd.Timestamp(a.year - 1, 9, 30); s0 = pd.Timestamp(o.Ba_Date[a.year - 1]); e1 = pd.Timestamp(a.spring_date)
    if v < T[0] or e1 > T[-1]: continue
    j = min(dom, key=lambda x: abs(x[1] - a.elevation))[0]; x = snow((T > v) & (T <= e1), j, a.elevation); y = snow((T > min(s0, v)) & (T <= e1), j, a.elevation) if min(s0, v) >= T[0] else (np.nan, np.nan)
    D.append((a.year, a.site_name, a.elevation, j + 1, a.bw * 1000, a.winter_ablation, isinstance(f0, str), (v - s0).days, *x, *y))
D = pd.DataFrame(D, columns="year site elev hru bw w_abl dated days_after_min snow_visit rain_visit snow_min rain_min".split()).dropna(subset=["snow_min"]); pd.set_option("display.width", 200)
print("top band stake-years:", [(int(a.year), a.site, a.elev, round(a.bw), round(a.snow_visit * now[a.hru - 1]), round(a.snow_min * now[a.hru - 1])) for a in D[D.hru == D.hru.max()].itertuples()]); print(D.groupby("hru")[["bw", "w_abl", "dated", "days_after_min", "snow_visit", "rain_visit", "snow_min", "rain_min"]].mean().round(2).to_string())
s = D.groupby("hru")[["bw", "snow_visit", "rain_visit", "snow_min", "rain_min"]].sum(); s["n"] = D.groupby("hru").size()
s["ratio visit"] = s.bw / s.snow_visit; s["ratio min"] = s.bw / s.snow_min; print(s[["n", "ratio visit", "ratio min"]].round(3).to_string())
Y = []
for y in range(2006, 2026):
    m = np.asarray((T > pd.Timestamp(o.Ba_Date[y - 1])) & (T <= pd.Timestamp(o.Bw_Date[y]))); A = sum(x[2] for x in dom); c = [(snow(m, h, e), h, a) for h, e, a in dom]
    Y.append((y, o.Bw[y] * 1000, *(sum(k[0] * a * q[h] for k, h, a in c) / A for q in (now, np.array([s["ratio min"].get(i + 1, now[i]) for i in range(len(z))])))))
Y = pd.DataFrame(Y, columns=["year", "USGS Bw", "snowfall now", "snowfall, ratio from minimum"]).set_index("year"); Y.loc["mean"] = Y.mean(); print(Y.round(0).to_string())
