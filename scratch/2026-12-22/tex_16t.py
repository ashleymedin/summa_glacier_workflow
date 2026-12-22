#!/usr/bin/env python3
"""Puts the 16t picks into glacier_forcing_runs.tex: the calibrated rows of tab:lemonslateparams and the searched rows of tab:streamparams: tex_16t.py <tex>."""
import importlib.util, os, sys
spec = importlib.util.spec_from_file_location("r", os.path.join(os.path.dirname(os.path.abspath(__file__)), "../2026-12-21/r16_vs_16t.py")); r = importlib.util.module_from_spec(spec)
src = open(spec.origin).read().split('if __name__')[0]; exec(compile(src, spec.origin, "exec"), r.__dict__)
P = {c: r.params(c, f, t) for c, f, t in (("lemon_general_stream", "onestage", 625), ("lemon_stream_grus", "onestage", 819), ("slate_general_stream", "onestage", 1137), ("slate_added_stream", "onestage", 1125),
     ("wolverine_general_stream", "onestage", 1023), ("wolverine_stream_delta", "onestage_s43", 1048), ("gulkana_general_stream", "onestage_s43", 1115), ("gulkana_stream", "onestage", 1101))}
def one(c, k):
    if k not in P[c]: return None
    x, q = P[c][k]; s = f"{x:.3g}" if k.startswith("glacStor") and x < 10 else r.fmt(k, x)
    return rf"\atlim{{{s}}}" if q < 0.02 or q > 0.98 else s
def cell(c, *ks): v = [one(c, k) for k in ks]; v = [x for x in v if x]; return ", ".join(v) if v else "--"
t = open(sys.argv[1]).read().split("\n"); LS = ["lemon_general_stream", "lemon_stream_grus", "slate_general_stream", "slate_added_stream"]
a = next(i for i, l in enumerate(t) if r"\label{tab:lemonslateparams}" in l)
def row(start, keys, cases=LS, lead=4, rng=None, frm=a):
    i = next(i for i in range(frm, len(t)) if t[i].startswith(start)); f = t[i].rstrip("\\ ").split(" & ")
    assert len(f) == lead + len(cases), (start, len(f)); f[lead:] = [cell(c, *keys) for c in cases]
    if rng: f[2] = rng
    t[i] = " & ".join(f) + r" \\"; print(t[i])
row(r"$\mu_\text{rain}^\text{upland}$", ["liquidPrecipMultip"], rng="0.2--2; 0.8--1.25 on Lemon added-data")
row(r"$\mu_\text{snow}^\text{upland}$", ["frozenPrecipMultip@upland"])
row(r"$\mu_\text{snow}^\text{G1}$", ["frozenPrecipMultip@glacier_gru1", "frozenPrecipMultip@glacier_gru2"])
for s, k in ((r"$\alpha_\text{max}$", ["albedoMax"]), (r"$\tau_\alpha$", ["albedoDecayRate"]), (r"$k_\text{sat}^\text{snow}$", ["k_snow"]), (r"$\xi_\text{mw}$", ["mw_exp"]), (r"$k_\text{sat}^\text{mac}$", ["k_macropore@upland"]),
             (r"\texttt{snowUnloading", ["snowUnloadingCoeff"]), (r"\texttt{refIntercept", ["refInterceptCapSnow", "refInterceptCapRain"]), (r"$k_\text{base}$", ["aquiferBaseflowRate"]), (r"$n_\text{base}$", ["aquiferBaseflowExp"]),
             (r"$\kappa_\text{inf}$", ["qSurfScale"]), (r"$\tau$ &", ["routingGammaScale"]), (r"$b$ &", ["routingGammaShape"]), (r"$\mu_\tau^\text{fast}$", ["glacStor_kIce", "glacStor_kSnow", "glacStor_kFirn"])): row(s, k)
i = next(i for i in range(a, len(t)) if t[i].startswith(r"$\mu_\text{snow}^\text{glac}$")); f = t[i].split(" & "); f[4] = cell("lemon_general_stream", "frozenPrecipMultip@glacier"); t[i] = " & ".join(f); print(t[i])
b = next(i for i, l in enumerate(t) if r"\label{tab:streamparams}" in l); G = ["wolverine_general_stream", "wolverine_stream_delta", "gulkana_general_stream", "gulkana_stream", "lemon_general_stream", "lemon_stream_grus"]
sl = lambda k: " / ".join(cell(c, k) for c in LS[2:])
def srow(start, new, k, last): i = next(i for i in range(b, len(t)) if t[i].startswith(start)); t[i] = new + " & " + " & ".join(cell(c, k) for c in G) + f" & {last} " + r"\\"; print(t[i])
srow("cold-air pooling", "cold-air pooling (K)", "wetlandPoolCooling", "--"); srow("fan outlet depth", "fan outlet depth (m)", "wetlandMinDepth", "--")
srow(r"$k_\text{base}$", r"$k_\text{base}$ (m~s\textsuperscript{--1})", "aquiferBaseflowRate", sl("aquiferBaseflowRate")); srow(r"$n_\text{base}$", r"$n_\text{base}$", "aquiferBaseflowExp", sl("aquiferBaseflowExp"))
open(sys.argv[1], "w").write("\n".join(t))
