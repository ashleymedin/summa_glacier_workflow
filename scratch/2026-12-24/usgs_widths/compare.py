"""Each stream case's reach widths against the USGS channel measurements at its gauge (open water since 2000, power law at mean flow)."""
import json, os, re, numpy as np, pandas as pd, netCDF4 as nc
W = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
SITES = [("Wolverine", "15236900", 5.28, ["wolverine_stream_delta", "wolverine_general_stream"]), ("Gulkana", "15478040", 2.34, ["gulkana_stream", "gulkana_general_stream"]),
         ("Lemon", "15052000", 5.39, ["lemon_stream_grus", "lemon_general_stream"]), ("Slate", "15564879", 2.29, ["slate_added_stream", "slate_general_stream"]),
         ("Salcha", "15484000", 51.5, ["salcha_general_stream_valley"]), ("Matanuska", "15284000", 120., ["matanuska_general_stream_valley"])]
for name, s, qm, cases in SITES:
    d = pd.DataFrame([f["properties"] for f in json.load(open(f"{W}/data/external/usgs_measurements/ch_{s}.json"))["features"]])
    d["Q"] = pd.to_numeric(d.channel_flow, errors="coerce") * .0283168; d["W"] = pd.to_numeric(d.channel_width, errors="coerce") * .3048
    d = d[(d.Q > 0) & (d.W > 0) & (d.measurement_type != "Ice") & (pd.to_datetime(d.time).dt.year >= 2000)]
    b, a = np.polyfit(np.log(d.Q), np.log(d.W), 1)
    near = d[(d.Q > .6 * qm) & (d.Q < 1.6 * qm)]
    print(f"{name}: USGS n={len(d)}, {np.exp(a) * qm ** b:.1f} m at mean flow {qm}; measured within 0.6-1.6x of it n={len(near)}, median {near.W.median():.1f}, quartiles {near.W.quantile(.25):.1f}-{near.W.quantile(.75):.1f}; {d.measurement_type.value_counts().to_dict()}")
    for c in cases:
        t = f"{W}/runs/{c}/summa_inputs/mizuroute.param"
        t = t if os.path.exists(t) else os.popen(f"find {W}/runs/{c} -maxdepth 3 -name '*.param' | head -1").read().strip()
        ws = float(re.search(r"(?m)^\s*wscale\s*=\s*(\S+)", open(t).read()).group(1))
        top = os.popen(f"find {W}/runs/{c} -maxdepth 2 -name topology.nc | head -1").read().strip()
        with nc.Dataset(top) as f:
            v = f.variables; area = np.asarray(v["area"][:]); seg = np.asarray(v["segId"][:]); down = np.asarray(v["downSegId"][:]); hs = np.asarray(v["hruToSegId"][:])
        up = {k: area[hs == k].sum() for k in seg}
        def tot(k): return up[k] + sum(tot(j) for j, q in zip(seg, down) if q == k)
        w = sorted(ws * np.sqrt(tot(k)) for k in seg)
        print(f"   {c}: {len(w)} reaches, {w[0]:.1f}-{w[-1]:.1f} m, outlet {w[-1]:.1f}")
