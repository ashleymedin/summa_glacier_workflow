"""Every split domain's reaches with the ice-front rule against add_stream_grus.py before it (git show 8f32123~1:add_stream_grus.py > _old_asg.py here)."""
import os, sys
HERE = os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")); sys.path[:0] = [HERE, os.path.dirname(os.path.abspath(__file__))]
import add_stream_grus as N, _old_asg as O
from domain_config import load_config
for y in sys.argv[1:]:
    c = load_config(os.path.join(HERE, "domains", y))
    for k in range(1, len(c["grus"]) + 1):
        try:
            a, b = O.gru_line(c, k), N.gru_line(c, k)
            print(y, k, "same" if a.equals_exact(b, 0) else f"CHANGED {a.length:.0f} -> {b.length:.0f}", flush=True)
        except Exception as e:
            print(y, k, "FAIL", type(e).__name__, str(e)[:120], flush=True)
