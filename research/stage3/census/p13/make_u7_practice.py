"""Book lesson 7.4 practice (Claude, 17 Dec 2026): 30 real Census 2 dips that were closed by a recorded check (rules L11, L16, L9 and the
repeat test, plus two pixel/literature-closed leads). The answer is the check that closed it. Writes u7-p01..p30.json and the lesson page."""
import glob, json, pathlib, numpy as np, pandas as pd
exec(open("research/stage3/census/p13/make_u7.py", encoding="utf-8").read().split("# 1. Momentum")[0])
U = pd.read_csv("data/census/p13_union_PRIVATE.csv"); U = U[U.kind == "real"].copy()
C = {}
for b in U.b.unique():
    c = pd.read_csv(f"data/census/b{b}/chain_targets.csv", comment="#"); C.update({int(r.tic): r for r in c.itertuples()})
E = pd.concat([pd.read_csv(f) for f in glob.glob("data/census/l11/ev_c_census*.csv")])
rng = np.random.default_rng(7)
def take(mask, n):
    s = U[mask].drop_duplicates("tic"); return s.iloc[rng.permutation(len(s))[:n]]
items = []
for r in take(U.L11 & ~U.L16 & ~U.REP, 7).itertuples():
    g = E[(E.sector == r.sector) & (E.camera == r.camera) & (np.abs(E.center - r.center) < 0.1)]; n = len(set(g.tic) - {r.tic})
    items.append((r, "s", f"{n} other stars in our hunt, on the same camera, dipped within 0.1 day of this one: the spacecraft."))
for r in take(U.REP & ~U.L16 & ~U.L11, 7).itertuples():
    P = float(C[int(r.tic)].P); items.append((r, "b", f"Folded at the binary's {P:.2f}-day period, the same moment on other orbits dips again, at least half as deep: it keeps time with the binary."))
for r in take(U.L9 & ~U.L16 & ~U.REP & ~U.L11, 7).itertuples():
    k = C[int(r.tic)]; P = float(k.P); ph = ((r.center - float(k.T0)) / P) % 1
    items.append((r, "q", f"The pair orbits every {P:.2f} days and the dip comes {ph:.2f} of an orbit after an eclipse, where a close pair's light swells and sinks."))
for r in take(U.L16 & ~U.REP & ~U.L11, 7).itertuples():
    items.append((r, "d", f"The dip removes {r.depth_ppm:,.0f} ppm. On this star the largest possible planet could block about {r.dmax:,.0f} ppm: it is a star, not a planet."))
items = [(x[0], x[1], x[2]) for x in items]
extra = [(201521488, 17, 1782.650, "s", "A momentum dump fired 0.86 day before; the pixels show the image sliding sideways, and the strongest dimming is on a neighbour star.", "KSPSAP_FLUX"),
         (283950549, 65, 3076.441, "g", "The dip starts exactly where the data restart after a gap, then the light climbs back for a day.", None)]
order = rng.permutation(len(items) + len(extra)); OPTS = "s:The spacecraft|b:The binary's own rhythm|q:Between a close pair's eclipses|d:Too deep for a planet|g:Edge of the data"
blocks = []
allq = [(int(r.tic), int(r.sector), float(r.center), a, w, None, r.product) for r, a, w in items] + [(t, s, c, a, w, col, "QLP") for t, s, c, a, w, col in extra]
for qi, j in enumerate(order, 1):
    tic, sec, cen, ans, why, col, prod = allq[j]
    t, y, dumps, used = light(tic, sec, col, prefer="tess-spoc" if str(prod).startswith("TESS-SPOC") else "qlp")
    half = 2.0 if ans != "b" else min(1.2 * float(C[tic].P), 6.0) if tic in C else 2.0
    tw, yw = window(t, y, cen, half)
    save(f"p{qi:02d}", tic, sec, tw, yw, f"Dip {qi}", f"TIC {tic}, sector {sec}. Blue: the dip Petrova flagged.", [dict(t=cen, label="dip", kind="dip")])
    blocks.append(f'<div class="tw-plot" data-src="u7-p{qi:02d}"></div>\n<div class="tw-pick" data-answer="{ans}" data-options="{OPTS}" data-why="{why.replace(chr(34), "&quot;")}"></div>\n')
page = f'''---
hide: [toc, footer]
title: "7.4 Practice: judge 30 real dips"
---

# Practice: judge 30 real dips

Thirty dips Petrova flagged in our Census. Every one was later closed by a check we can repeat, and none is a planet. For each, look at the light and choose what made the dip. Then read why. Your first answer to each counts; the score stays in this browser only.

<p class="tw-pick-score"></p>

Tips from lessons 7.1 to 7.3: a dip that repeats on the binary's rhythm, sits a quarter orbit from an eclipse, is far too deep, starts at a gap, or appears in many stars at once is not a planet. When the light alone cannot tell, the answer came from a check you cannot see here (other stars, other orbits, the star's size): guess, then read why.

{chr(10).join(blocks)}
## Sources

- Census 2 batches 101 to 150, tier-1 real dips, and the checks that closed them: `research/stage3/census/p13/` (leak_study.py, the union table) and `research/PETROVA-LESSONS-REGISTER.md` (rules L9, L11, L16). TIC 201521488 and 283950549: `research/stage3/census/LEADS-B137-150-CHECK-2026-12-17.md`, `research/stage3/census/OPEN5-CHECK-2026-12-16.md`.
- Plot data: `research/stage3/census/p13/make_u7_practice.py`, TESS light curves from MAST, binned to 30 minutes.
'''
pathlib.Path("book/docs/learn/u7/l4-practice-judge-30-dips.md").write_text(page, encoding="utf-8")
print("questions", len(blocks), "answers", pd.Series([allq[j][3] for j in order]).value_counts().to_dict())
