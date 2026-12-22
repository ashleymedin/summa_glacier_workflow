#!/usr/bin/env python3
"""Whether better-rounded trials than the balanced pick sit on the merged 16t fronts: Lemon added-data's by Thomas Glacier's balance, Slate general's by its snowfall multiplier; and each pick's rank on every objective: pick_check.py."""
import glob, os, sys
import netCDF4 as n, numpy as np, pandas as pd
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "runs"); sys.path.insert(0, R); import post_merge as p
pd.set_option("display.width", 220); pd.set_option("display.max_columns", 40)
def load(c, names=("onestage", "onestage_s43")):
    out = []
    for s in names:
        with n.Dataset(sorted(glob.glob(f"{R}/{c}/{s}/output/*_calibration.nc"))[0]) as d:
            o = np.ma.filled(d["objective"][:].astype(float), np.nan); t = [x.strip() for x in d["objective"].target.split(",")]; g = [x.strip() for x in d["objective"].sense.split(",")]
            X = pd.DataFrame(o, columns=t); X.insert(0, "trial", range(1, len(X) + 1)); X.insert(0, "seed", s)
            for v in d.variables:
                if d[v].ndim == 1 and len(d[v]) == len(o) and "recip" in v: X[v] = np.ma.filled(d[v][:].astype(float), np.nan)
            out.append(X)
    return pd.concat(out, ignore_index=True).dropna(), t, g
def front(X, t, g):
    L = np.column_stack([-X[k] if s == "maximize" else X[k] for k, s in zip(t, g)]); return X[[not ((L <= l).all(1) & (L < l).any(1)).any() for l in L]]
for c in ("lemon_stream_grus", "lemon_general_stream", "slate_added_stream", "slate_general_stream"):
    X, t, g = load(c); F = front(X, t, g); b = p.merged_picks(c, ["onestage", "onestage_s43"])[0]["balanced"]; B = X[(X.seed == b[0]) & (X.trial == b[1])]
    print(f"\n== {c}: front {len(F)} of {len(X)}; spans", {k: (round(F[k].min(), 2), round(F[k].max(), 2)) for k in t}); print("pick\n", B.round(3).to_string())
    q = pd.DataFrame({k: ((F[k] > B[k].iloc[0]).mean() if s == "maximize" else (F[k] < B[k].iloc[0]).mean()) for k, s in zip(t, g)}, index=["share of the front better"]); print(q.round(2).to_string())
    L = np.column_stack([-F[k] if s == "maximize" else F[k] for k, s in zip(t, g)]); r = pd.DataFrame(L).rank(pct=True).values  # rank rather than span, which a few very poor members stretch
    print("least worst rank\n", F.iloc[np.argsort(r.max(1))[:4]].round(3).to_string()); print("nearest ideal by rank\n", F.iloc[np.argsort(np.linalg.norm(r, axis=1))[:4]].round(3).to_string())
    if "wgms_amce_01506" in t and "mass_balance" in t:
        G = F[F.wgms_amce_01506 < 700]; print(len(G), "members with Thomas < 700 mm; best NSE\n", G.sort_values("discharge", ascending=False).head(4).round(3).to_string()); print("coldest error\n", G.sort_values("stream_temperature").head(3).round(3).to_string())
