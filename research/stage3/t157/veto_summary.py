"""T157 veto price, summary. Rules: T157-VETO-PRICE-RULES-2026-11-30.md (committed 30 Nov, 6:54 am, before any run). Written before any output.

It stops before printing a new number unless (1) the unchanged scorer gives 124 real and 53 upside-down alarms with the cap (174 and 79 without)
and 968 possible planets, and (2) F4's filed rows come out again: dump hold fully +19 planets, +46 real and +5 upside-down, and step
+23, +155 and +113. The decision rule is applied as written: under +1.0 point, or over 50 real or 26 upside-down added alarms = closed."""
import json, sys
import numpy as np

A = "D:/second-sun/data/astra/claude-t157"
F1 = "D:/second-sun/data/fable/f1/f1_trial_classes.json"
rows, bg, conf = [], [], None
for c in ("g2", "g3"):
    d = json.load(open(f"{A}/planets-{c}-V0.json"))
    if conf is not None and conf != d["configs"]:
        sys.exit("STOP: the two campaigns used different options")
    conf = d["configs"]
    rows += d["rows"]
    bg += d["background"]
cls = {(r["campaign"], r["trial"]): r["cat"] for r in json.load(open(F1))}
phys = [r for r in rows if cls[r["campaign"], r["trial"]] != "above"]
n = len(conf)
ix = {name: k for k, name in enumerate(conf)}


def rate(sub, k, arm="real"):
    num, den = np.zeros(5), np.zeros(5)
    for r in sub:
        den[r["bin"]] += 1
        num[r["bin"]] += r[arm][k]
    return 100 * float(np.mean(num / den))


def count(k, arm):
    return sum(1 for e in bg if e["kind"] == arm and e["options"][k])


base = ix["B+C96"]
freed = lambda k: sum(r["real"][k] for r in phys) - sum(r["real"][base] for r in phys)
added = lambda k, arm: count(k, arm) - count(base, arm)
checks = {
    "1,098 planets": (len(rows), 1098), "968 possible planets": (len(phys), 968),
    "B alarms without the cap": ((count(ix["B"], "real"), count(ix["B"], "flip")), (174, 79)),
    "B alarms with the cap": ((count(base, "real"), count(base, "flip")), (124, 53)),
    "B planet score on possible planets": (round(rate(phys, ix["B"]), 1), 48.4),
    "F4 dump hold fully (planets, real, upside-down)": ((freed(ix["B+C96-dump-text"]), added(ix["B+C96-dump-text"], "real"), added(ix["B+C96-dump-text"], "flip")), (19, 46, 5)),
    "F4 step (planets, real, upside-down)": ((freed(ix["B+C96-step"]), added(ix["B+C96-step"], "real"), added(ix["B+C96-step"], "flip")), (23, 155, 113)),
}
bad = [f"{k}: got {a}, expected {b}" for k, (a, b) in checks.items() if a != b]
for k, (a, b) in checks.items():
    print("check", k, a, "OK" if a == b else f"EXPECTED {b}")
if bad:
    sys.exit("STOP: a check failed, so no new number is printed")

stars = sorted({(r["campaign"], r["star"]) for r in phys})
pos = {s: i for i, s in enumerate(stars)}
den = np.zeros((len(stars), 5))
suc = np.zeros((len(stars), 5, n))
for r in phys:
    i = pos[r["campaign"], r["star"]]
    den[i, r["bin"]] += 1
    suc[i, r["bin"]] += np.array(r["real"], float)
w = np.random.default_rng(2026113010).multinomial(len(stars), np.full(len(stars), 1 / len(stars)), size=4000)
dd = w @ den
ok = (dd > 0).all(1)
boot = ((w[ok] @ suc.reshape(len(stars), -1)).reshape(-1, 5, n) / dd[ok][:, :, None]).mean(1)

print("\nnew options (with the depth cap, against B with the cap; 968 possible planets):")
for name in ("p1_veto", "orbit_lock", "p1_veto+orbit_lock"):
    k = ix["B+C96-" + name]
    pts = rate(phys, k) - rate(phys, base)
    lo, hi = np.quantile(100 * (boot[:, k] - boot[:, base]), [0.025, 0.975])
    r_, f_ = added(k, "real"), added(k, "flip")
    bumps = sum(r["flip"][k] for r in phys) - sum(r["flip"][base] for r in phys)
    closed = pts < 1.0 or r_ > 50 or f_ > 26
    why = [t for t, c in (("under +1.0 point", pts < 1.0), ("over 50 real alarms", r_ > 50), ("over 26 upside-down alarms", f_ > 26)) if c]
    print(f"  {name} off: +{freed(k)} planets, {pts:+.2f} points (95% {lo:+.2f} to {hi:+.2f}); planted bumps +{bumps}; real alarms +{r_}, upside-down +{f_}"
          f" -> {'CLOSED (' + '; '.join(why) + ')' if closed else 'OPEN: write a preregistered softer rule on fresh planets'}")
print("\nDesign price on the choosing planets only. It is not a P gain, and nothing is adopted.")
