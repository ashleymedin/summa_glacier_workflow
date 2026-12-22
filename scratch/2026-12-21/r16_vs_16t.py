#!/usr/bin/env python3
"""LaTeX tabular of round 16 against round 16t for each basin's setup: the balanced trial of each (16t: merged front of its two seeds), parameters and scores.
A 16t value is blue (\\moved) when it sits more than 10% of its search range from round 16's (log for ranges of a decade or more) and the seeds agree: the balanced trials of
both 16t seeds lie beyond both round-16 seeds' on that side, their means more than 10% apart. Red (\\atlim) within 2% of a limit.

    r16_vs_16t.py > tab_r16_vs_16t.tex
"""
import glob, os, sys
import netCDF4 as nc4, numpy as np, pandas as pd
GL = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
sys.path.insert(0, os.path.join(GL, "runs")); sys.path.insert(0, os.path.join(GL, "scratch/2026-12-15/r16"))
import post_merge as PM  # noqa: E402
# label, round-16 (case, folder, sample), 16t (case, [folders])
PAIRS = [("Wolverine general", ("wolverine_general", "calibration_r15_noflow", 392), ("wolverine_general_stream", ["onestage", "onestage_s43"])),
         ("Gulkana general", ("gulkana_general", "calibration_r16", 461), ("gulkana_general_stream", ["onestage", "onestage_s43"])),
         ("Wolverine added", ("wolverine_added_10b", "calibration_r16", 464), ("wolverine_stream_delta", ["onestage", "onestage_s43"])),
         ("Gulkana added", ("gulkana_added_10b", "calibration_r16_s43", 434), ("gulkana_stream", ["onestage", "onestage_s43"]))]
SEEDS16 = {"wolverine_general": ["calibration_r15_noflow", "calibration_r16_s43"]}  # round-16 folders of the two seeds, else calibration_r16 and calibration_r16_s43
NAMES = [("liquidPrecipMultip", r"$\mu_\text{rain}$"), ("frozenPrecipMultip@upland", r"$\mu_\text{snow}^\text{upland}$"),
         ("frozenPrecipMultip@glacier", r"$\mu_\text{snow}^\text{glac}$"), ("albedoMax", r"$\alpha_\text{max}$"),
         ("albedoDecayRate", r"$\tau_\alpha$ (s)"), ("k_snow", r"$k_\text{sat}^\text{snow}$ (m~s\textsuperscript{--1})"),
         ("mw_exp", r"$\xi_\text{mw}$"), ("k_macropore@upland", r"$k_\text{sat}^\text{mac}$ (m~s\textsuperscript{--1})"),
         ("frac_sand@glacDbr", r"$\lambda_\text{mnrl}$ (W~m\textsuperscript{--1}~K\textsuperscript{--1})"),
         ("aquiferBaseflowRate", r"$k_\text{base}$ (m~s\textsuperscript{--1})"), ("aquiferBaseflowExp", r"$n_\text{base}$"),
         ("qSurfScale", r"$\kappa_\text{inf}$"), ("routingGammaScale", r"$\tau$ (s)"), ("routingGammaShape", r"$b$"),
         ("glacStor_kIce", r"$\tau_\text{fast}$ (h)"), ("glacStor_kSnow", r"$\tau_\text{med}$ (h)"), ("glacStor_kFirn", r"$\tau_\text{slow}$ (h)")]


def params(case, name, s):
    """{parameter: (value, position in its search range 0-1)} of one trial."""
    with nc4.Dataset(sorted(glob.glob(os.path.join(GL, "runs", case, name, "output", "*_calibration.nc")))[0]) as d:
        i = int(np.flatnonzero(d["sample"][:] == s)[0]) if "sample" in d.variables else s - 1
        out = {}
        for v in d.variables.values():
            if getattr(v, "sampled", 0) != 1 or v.dimensions[:1] != ("sample",):
                continue
            x, lo, hi = float(np.ravel(v[i])[0]), v.lower_bound, v.upper_bound
            if hi <= lo:  # held fixed, not searched
                continue
            f = np.log10 if v.transformation == "log" or (lo > 0 and hi >= 10 * lo) else (lambda y: y)
            if v.name == "frac_sand@glacDbr":  # compared as the conductivity it sets
                lam = lambda y: (8.80 * y + 0.292) / (y + 0.1)  # noqa: E731
                out[v.name] = (x, (lam(x) - lam(lo)) / (lam(hi) - lam(lo)))
            else:
                out[v.name] = (x, (f(x) - f(lo)) / (f(hi) - f(lo)))
        return out


def fmt(name, x):
    if name == "frac_sand@glacDbr":
        return f"{(8.80 * x + 0.292) / (x + 0.1):.1f}"
    if name.startswith("glacStor"):
        return f"{x / 3600:.2g}" if x < 36000 else f"{x / 3600:.0f}"
    if x != 0 and (abs(x) < 0.01 or abs(x) >= 1000):
        m, e = f"{x:.1e}".split("e")
        return rf"${m}\times10^{{{int(e)}}}$"
    return f"{x:.3g}" if x < 1 else f"{x:.2f}" if x < 10 else f"{x:.3g}"


def seed_shift(c16, c16t, names):
    """{parameter: shift of 16t's mean position from round 16's} where both seeds of each round agree on its side, over the seeds' balanced trials."""
    a, b = ([params(c, *PM.merged_picks(c, [f])[0]["balanced"]) for f in fs]
            for c, fs in ((c16, SEEDS16.get(c16, ["calibration_r16", "calibration_r16_s43"])), (c16t, names)))
    out = {}
    for k in set(a[0]) & set(b[0]):
        x, y = [q[k][1] for q in a], [q[k][1] for q in b]
        if max(x) < min(y) or max(y) < min(x):
            out[k] = np.mean(y) - np.mean(x)
    return out


def cell(name, p, base=None, shift=None):
    if name not in p:
        return "--"
    x, pos = p[name]
    t = fmt(name, x)
    if min(pos, 1 - pos) < 0.02:
        t = rf"\atlim{{{t}}}"
    if base is not None and name in base and abs(pos - base[name][1]) > 0.10 and abs(shift.get(name, 0)) > 0.10 \
            and shift[name] * (pos - base[name][1]) > 0:
        t = rf"\moved{{{t}}}"
    return t


def score(case, name, s):
    """Scores of one trial, {column: value}: its evaluation row, or the search's own calibration objectives until it is evaluated."""
    f = os.path.join(GL, "runs", case, name + "_evaluation", "evaluation.csv")
    if os.path.exists(f):
        d = pd.read_csv(f); r = d[d["sample"] == s]
        if not r.empty:
            return r.iloc[0].to_dict()
    with nc4.Dataset(sorted(glob.glob(os.path.join(GL, "runs", case, name, "output", "*_calibration.nc")))[0]) as d:
        o = d["objective"]
        return {"cal_" + t.strip(): float(x) for t, x in zip(o.target.split(","), o[s - 1])}


cols = []
for lab, (c16, n16, s16), (c16t, names) in PAIRS:
    try:
        picks, _, _, _ = PM.merged_picks(c16t, names)
        n, s = picks["balanced"]
        cols.append((lab, (c16, n16, s16, params(c16, n16, s16), score(c16, n16, s16)), (c16t, n, s, params(c16t, n, s), score(c16t, n, s), seed_shift(c16, c16t, names))))
    except (IndexError, FileNotFoundError):
        print(f"% {lab}: 16t search not here yet", file=sys.stderr)
k = len(cols)
print(r"\begin{tabular}{@{}l" + "rr" * k + r"@{}}\toprule")
print("".join(f" & \\multicolumn{{2}}{{c}}{{{lab}}}" for lab, _, _ in cols) + r" \\")
print(" ".join(f"\\cmidrule(lr){{{2 + 2 * i}-{3 + 2 * i}}}" for i in range(k)))
print(" ".join(["trial"] + [f"& {a[2]} & {b[2]}" for _, a, b in cols]) + r" \\")
print(r"\midrule\multicolumn{%d}{@{}l}{\textbf{\textit{Parameters}}} \\*" % (1 + 2 * k))
for n, lab in NAMES:
    print(lab + "".join(f" & {cell(n, a[3])} & {cell(n, b[3], a[3], b[5])}" for _, a, b in cols) + r" \\")
pool = sorted({v for _, _, b in cols for v in b[3] if v not in dict(NAMES) and not any(v in a[3] for _, a, _ in cols)})
for v in pool:
    print(v.replace("_", r"\_") + "".join(f" & -- & {cell(v, b[3])}" for _, _, b in cols) + r" \\")
print(r"\midrule\multicolumn{%d}{@{}l}{\textbf{\textit{Scores, calibration / held out}}} \\*" % (1 + 2 * k))
def two(d, k):
    a, b = d.get("cal_" + k, np.nan), d.get("eval_" + k, np.nan)
    return "--" if np.isnan(a) else f"{a:.2f} / " + ("--" if np.isnan(b) else f"{b:.2f}")
for lab, key in [("discharge NSE", "discharge"), ("water temperature RMSE (K)", "stream_temperature"), ("seasonal balances, RMSE (mm)", "mass_balance"), ("annual balances, RMSE (mm)", "wgms_amce")]:
    print(lab + "".join(f" & {two(a[4], key)} & {two(b[4], key)}" for _, a, b in cols) + r" \\")
print(r"\bottomrule\end{tabular}")
