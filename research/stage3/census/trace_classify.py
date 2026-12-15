"""Classify lead_check traces (Claude, 15 Dec 2026): an event whose phase on the light-measured binary period has a deep fold
(>= 1,000 ppm) in the OTHER light at the same phase is an eclipse repeat ('eclipse at its own phase'); otherwise 'survivor'. Usage: trace_classify.py <trace files...>"""
import sys, re
out = {}
for fn in sys.argv[1:]:
    for blk in open(fn).read().split("=== ")[1:]:
        head = blk.split("\n")[0].split(); m = re.search(r"same phase in OTHER light: (-?[\d.]+) ppm over (\d+)", blk)
        ph = re.search(r"lead phase ([\d.]+)", blk); P = re.search(r"binary P ([\d.]+) d", blk)
        if not (m and ph):
            lab = "no trace"
        else:
            lab = "eclipse at its own phase" if float(m.group(1)) >= 1000 and int(m.group(2)) >= 5 else "survivor"
        out.setdefault(lab, []).append((head[0], head[1], ph.group(1) if ph else "", m.group(1) if m else "", P.group(1) if P else ""))
for k, v in out.items():
    print(k, len(v), "events,", len({x[0] for x in v}), "stars")
for x in out.get("survivor", []) + out.get("no trace", []):
    print("  ", *(f or "nan" for f in x))  # empty field -> nan, so 5 columns always (FIX 16 Dec 2026: 4-column no-trace rows crashed survivors.py, triage failed b110 on)
