#!/usr/bin/env python3
"""The balanced 16t pick (nearest the ideal point with each objective scaled by its span on the merged front) beside the one nearest it by rank on the front; and, over all trials, how the rain and snow multipliers go with the water temperature error: pick_rules.py."""
import contextlib, io, runpy
import numpy as np, pandas as pd
with contextlib.redirect_stdout(io.StringIO()): S = runpy.run_path(__file__.replace("pick_rules", "pick_check"))
load, front, p = S["load"], S["front"], S["p"]; pd.set_option("display.width", 220)
for c in ("wolverine_stream_delta", "wolverine_general_stream", "gulkana_stream", "gulkana_general_stream", "lemon_stream_grus", "lemon_general_stream", "slate_added_stream", "slate_general_stream"):
    X, t, g = load(c); F = front(X, t, g); b = p.merged_picks(c, ["onestage", "onestage_s43"])[0]["balanced"]
    r = pd.DataFrame(np.column_stack([-F[k] if s == "maximize" else F[k] for k, s in zip(t, g)])).rank(pct=True).values
    A = pd.concat([X[(X.seed == b[0]) & (X.trial == b[1])], F.iloc[[np.argmin(np.linalg.norm(r, axis=1))]]]); A.index = ["span", "rank"]
    print(f"\n== {c}, front {len(F)}"); print(A.round(2).to_string())
    m = [v for v in X if "recip" in v]; good = X[X.discharge > X.discharge.quantile(0.5)]
    print("rank corr with temperature RMSE, better half on discharge:", good[m].corrwith(good.stream_temperature, method="spearman").round(2).to_dict(), "| with NSE:", good[m].corrwith(good.discharge, method="spearman").round(2).to_dict())
