r"""RS-061 (Claude, 3 Dec 2026): independent N-body of Kepler-47 from Orosz et al. 2019 Table (Initial Cartesian Barycentric
Conditions, T_ref BJD 2454965.0, au and au/day). Step 1 validates against the paper's own future-transit table (2019 to 2026);
step 2 lists transits across Donnie's T184 windows (BTJD 4590 to 4840). Line of sight chosen by matching step 1."""
import re, numpy as np, rebound
G = 2.959122082855911e-4
M = [9.573912601143495e-01, 3.416626576742950e-01, 6.208164703811071e-06, 5.711706000000001e-05, 9.530601983442541e-06]
X = [[2.092317942847221e-02, -1.364205200783173e-05, -1.988193746560007e-03, 1.350420386068420e-03, 1.239137665559171e-04, 1.835286133723581e-02],
     [-5.866162141774457e-02, 3.791628623967441e-05, 5.649120240556342e-03, -3.786681230811973e-03, -3.471736278879929e-04, -5.142910738078619e-02],
     [1.302102743834203e-01, 8.812713793817102e-04, 2.500211844794519e-01, -3.299902928667536e-02, 1.256761297656883e-04, 1.739447523236208e-02],
     [2.398289447308760e-01, 8.391663271667140e-04, -6.478290001132635e-01, 2.207346827176963e-02, -3.936013341278077e-04, 8.701783937203954e-03],
     [-3.872087634688049e-01, 5.540095504781927e-03, 9.270974333301998e-01, -1.773342551338714e-02, 4.205823582940745e-04, -7.191666020340975e-03]]
RS = [0.964 * 0.00465047, 0.3506 * 0.00465047]   # stellar radii in au (Orosz 2019 values, approximate)
T0, T1, DT = 2454965.0, 2457000.0 + 4900.0, 0.005


def run(los):
    sim = rebound.Simulation(); sim.G = G; sim.integrator = "ias15"
    for m, x in zip(M, X):
        sim.add(m=m, x=x[0], y=x[1], z=x[2], vx=x[3], vy=x[4], vz=x[5])
    ax = {"z+": (0, 1, 2, 1), "z-": (0, 1, 2, -1), "x+": (2, 1, 0, 1), "x-": (2, 1, 0, -1)}[los]
    a, b, d, sgn = ax
    ev = []; prev = None; t = 0.0
    while t < T1 - T0:
        t += DT; sim.integrate(t)
        p = sim.particles
        cur = [[p[k].xyz[a] - p[s].xyz[a] for s in (0, 1)] for k in (2, 3, 4)]
        if prev:
            for k in range(3):
                for s in range(2):
                    if prev[k][s] * cur[k][s] < 0 and sgn * (p[k + 2].xyz[d] - p[s].xyz[d]) > 0:
                        f = prev[k][s] / (prev[k][s] - cur[k][s]); tc = t - DT + f * DT
                        if abs(p[k + 2].xyz[b] - p[s].xyz[b]) < RS[s] * 1.05:
                            ev.append((T0 + tc - 2457000.0, "bdc"[k], "AB"[s]))
        prev = cur
    return ev


L = open("data/papers_rs061_2026-12-03/src/orosz_ms.tex", encoding="utf-8").read().splitlines()[2650:2770]
paper, cur = [], None
for l in L:
    cur = "b" if "Inner Planet" in l else "d" if "Middle Planet" in l else "c" if "Outer Planet" in l else cur
    m = re.match(r"\$(\d+\.\d+)", l.strip())
    if m and cur: paper.append((float(m.group(1)) - 2000.0, cur))
best = None
for los in ("z+", "z-", "x+", "x-"):
    ev = run(los); A = [(t, k) for t, k, s in ev if s == "A"]
    diffs = [min((abs(t - u) for u, j in A if j == k), default=99) for t, k in paper]
    med = float(np.median(diffs)); print(los, "events", len(ev), "| median |diff| to paper (d)", round(med, 4), "| max", round(max(diffs), 3), flush=True)
    if best is None or med < best[0]: best = (med, los, ev)
med, los, ev = best
print("chosen line of sight", los)
donnie = [(4593.78822, "b", "A"), (4597.80653, "c", "B"), (4598.82235, "c", "B"), (4600.39706, "c", "A"), (4602.68680, "c", "B"),
          (4642.89824, "b", "A"), (4786.21538, "b", "A"), (4787.94342, "b", "B"), (4834.30227, "b", "B"), (4834.41916, "b", "A")]
for t, k, s in donnie:
    m = [u for u, j, r in ev if j == k and r == s]
    j = min(m, key=lambda u: abs(u - t)) if m else None
    print(f"Donnie {k}/{s} {t:.5f} | ours {j:.5f} | diff {(t - j) * 24:+.2f} h" if j else f"Donnie {k}/{s} {t:.5f} | ours none")
print("ours, BTJD 4590 to 4840:", [(round(t, 4), k, s) for t, k, s in ev if 4590 < t < 4840])
