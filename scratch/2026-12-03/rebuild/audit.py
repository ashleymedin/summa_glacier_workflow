"""Each built case in cases.yaml against its template: decisions, parameter lines and output variables that differ and that
cases.yaml does not set. Usage: python scratch/2026-12-03/rebuild/audit.py [case ...]  (run from the workflow root)"""
import os, sys, yaml

def decisions(path):
    d = {}
    for line in open(path):
        w = line.split()
        if len(w) >= 2 and not line.lstrip().startswith(("!", "'")):
            d[w[0]] = w[1]
    return d

def params(path):
    p = {}
    for line in open(path):
        if "|" in line and not line.lstrip().startswith(("!", "'")):
            w = [s.strip() for s in line.split("|")]
            try: p[w[0]] = tuple(float(x.replace("d", "e")) for x in w[1:4])
            except ValueError: pass
    return p

def outputs(path):
    return {line.split("|")[0].strip() for line in open(path) if line.strip() and not line.lstrip().startswith("!")}

cases = yaml.safe_load(open("cases.yaml"))
names = sys.argv[1:] or [k for k, v in cases.items() if isinstance(v, dict) and "dest" in v]
for name in names:
    spec = cases[name]
    inp, tpl = os.path.join(spec["dest"], "summa_inputs"), spec.get("template")
    if not os.path.isdir(inp) or not tpl:
        print(f"{name}: {'not built' if tpl else 'no template'}"); continue
    tpl = os.path.normpath(tpl)
    out = []
    dc, dt, own = decisions(f"{inp}/modelDecisions.txt"), decisions(f"{tpl}/modelDecisions.txt"), set(spec.get("decisions", {}))
    for k in sorted(set(dc) | set(dt)):
        if k not in own and dc.get(k) != dt.get(k):
            out.append(f"decision {k}: case {dc.get(k)} template {dt.get(k)}")
    pc, pt = params(f"{inp}/localParamInfo.txt"), params(f"{tpl}/localParamInfo.txt")
    miss, extra = sorted(set(pt) - set(pc)), sorted(set(pc) - set(pt) - set(spec.get("local_params", {})))
    if miss: out.append("params missing: " + " ".join(miss))
    if extra: out.append("params extra: " + " ".join(extra))
    oc, ot = f"{inp}/outputControl.txt", f"{tpl}/outputControl.txt"
    if os.path.exists(oc) and os.path.exists(ot):
        m = sorted(outputs(ot) - outputs(oc))
        if m: out.append("outputs missing: " + " ".join(m))
    print(f"{name}: " + ("matches" if not out else "\n  " + "\n  ".join(out)))
