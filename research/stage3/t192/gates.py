"""T192 gates, written 14 Dec 2026 8:41 pm BEFORE any arm result (Claude). Prereg: research/stage3/T192-SHORT-PLANTS-PREREG-2026-12-14.md.
A = data/astra/059j (frozen grid, short plants), B = 059k (short boxes, short plants), L = 059l (short boxes, standard T156 plants), F = 033 (frozen, standard: 888)."""
import json, glob, os, numpy as np
D = r"D:\second-sun\data\astra"


def found(arm):
    out = {}
    for c in ("g2", "g3"):
        for r in json.load(open(os.path.join(D, arm, "scored", f"T156_new-{c}-B.json")))["rows"]:
            out[(c, r["trial"], r["star"])] = bool(r["real_found"])
    return out


def flip_tier1(arm):
    """Unique upside-down background events (not a planted transit) at tier 1 over the arm's generated groups."""
    s = set()
    for f in glob.glob(os.path.join(D, arm, "generated-B-g*", "**", "groups", "*.json"), recursive=True):
        g = json.load(open(f))
        for e in g.get("events", []):
            if e.get("kind") == "flip" and not e.get("recovered") and str(e.get("tier", "")).startswith("1"):
                s.add((int(e["tic"]), int(e["sector"]), round(float(e["center"]), 2)))
    return len(s)


A, B, L, F = found("059j"), found("059k"), found("059l"), found("033")
k = sorted(A.keys() & B.keys()); a = np.array([A[x] for x in k]); b = np.array([B[x] for x in k]); star = np.array([x[2] for x in k])
na, nb = int(a.sum()), int(b.sum()); gain = (nb - na) / max(na, 1)
rng = np.random.default_rng(1); us = np.unique(star); idx = {s: np.where(star == s)[0] for s in us}; boot = []
for _ in range(2000):
    pick = np.concatenate([idx[s] for s in rng.choice(us, len(us))]); boot.append(100 * (b[pick].sum() - a[pick].sum()) / len(pick))
lo = float(np.percentile(boot, 10))
kl = L.keys() & F.keys(); nl, nf = sum(L[x] for x in kl), sum(F[x] for x in kl)
fa, fb = flip_tier1("059j"), flip_tier1("059k")
g1 = gain >= 0.20 and lo > 5.0; g2 = nl >= nf * (1 - 0.005); g3 = fb <= fa * 1.10
print(f"short plants found: A {na} B {nb} of {len(k)} (gain {100*gain:.1f}%; B-A {100*(nb-na)/len(k):.1f} points, star-cluster 90% lower bound {lo:.1f} points) -> gate 1 {'PASS' if g1 else 'FAIL'}")
print(f"standard T156 found: frozen {nf}, short-box grid {nl} -> gate 2 {'PASS' if g2 else 'FAIL'}")
print(f"upside-down tier-1 background events: A {fa} B {fb} -> gate 3 {'PASS' if g3 else 'FAIL'}")
print("VERDICT:", "ADOPT for 1.1" if (g1 and g2 and g3) else "NOT ADOPTED")
# Self-test 8:53 pm on finished arms: found('059g') = 888 of 1,986 (matches compare_arm_a); flip_tier1 059g 158, 059h 157 (FIX 114 alarm-neutral, agrees).
