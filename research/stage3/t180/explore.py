r"""T180: extra checks made AFTER the fixed results were seen. They are exploratory, and they can't change any lead's fixed word.
L6: strong dips repeat about every 4.67 days. Measure that period and look at where the lead falls in its orbit.
L5: use the six strong dips (the lead and five others) to look for one period, and compare how the light's centre moves in each one.
L2: other strong dips at the same length, after leaving out the pair's own eclipses.
It uses full_check.py's own functions unchanged, and only the stars of L2, L5 and L6."""
import json
import numpy as np
import full_check as F


def sectors_of(star):
    by = {}
    for s, pr, p in F.products(star):
        by.setdefault(s, {})[pr] = p
    out = []
    for s in sorted(by):
        for pr in ("SPOC", "TESS-SPOC", "QLP"):
            if pr in by[s]:
                c, _, _ = F.columns(by[s][pr])
                t, f = F.series(c, F.clean_name(c))
                if len(t) >= 200:
                    out.append((s, t, f))
                    break
    return out, by


def ppm(v):
    return round(1e6 * float(v))


def l6():
    star, sec, c, dh, dep, *_ = F.LEADS["L6"]
    d, lead = dh / 24, (c, dh / 24)
    secs, _ = sectors_of(star)
    b = json.loads((F.D / "L6.json").read_text())["period"]
    per = F.find_period(secs, [4.673], .2, lead)
    v = per["visits"]
    print(f"L6 short period: OK {per['ok']}, P {per['P']:.5f} d, t0 {per['t0']:.3f}, box {per['dur']} d, {len(v)} orbits, usual depth {ppm(np.median([x['depth'] for x in v]))} ppm; second eclipse:",
          per["second"] and (round(per["second"]["phase"], 4), per["second"]["dur"], len(per["second"]["visits"]), ppm(np.median([x["depth"] for x in per["second"]["visits"]]))))
    print("  14.8-day period from the fixed check:", round(b["P"], 5), "usual depth", ppm(np.median([x["depth"] for x in b["visits"]])), "in", len(b["visits"]), "orbits")
    print("  the lead's place in the short orbit (0 = its main eclipse):", round(((c - per["t0"]) / per["P"]) % 1, 4))
    print("  the lead's place in the 14.8-day orbit:", round(((c - b["t0"]) / b["P"]) % 1, 4))
    w, vis = F.same_place(secs, per, lead, dep * 1e-6)
    hit = [x["snr"] >= 3 and x["depth"] >= .5 * dep * 1e-6 for x in vis]
    print(f"  the same place in the short orbit: {w}; {sum(hit)} of {len(hit)} orbits with a depth limit")
    allv = F.visits(secs, c, per["P"], d, None, lead)
    print(f"  all measurable orbits at that place: {len(allv)}, usual depth {ppm(np.median([x['depth'] for x in allv]))} ppm (lead {dep}); "
          f"deeper than 0: {sum(x['depth'] > 0 for x in allv)}")
    for off in (-.15, -.10, -.05, .05, .10, .15):
        z = F.visits(secs, c + off * per["P"], per["P"], d, None, lead)
        print(f"    for comparison, {off:+.2f} of an orbit away: {len(z)} orbits, usual depth {ppm(np.median([x['depth'] for x in z]))} ppm")


def shift(t, x, y, c, d):
    a, b = F.strength(t, x, c, d), F.strength(t, y, c, d)
    return a and b and (a["depth"], a["snr"], b["depth"], b["snr"])


def l5():
    star, sec, c, dh, dep, *_ = F.LEADS["L5"]
    d = dh / 24
    secs, by = sectors_of(star)
    r = json.loads((F.D / "L5.json").read_text())
    dips = sorted([(o["sector"], o["time"]) for o in r["others"]["real"]] + [(sec, c)])
    print("L5 dips (others are placed to about 1.5 h):", [(s, round(t, 2)) for s, t in dips])
    for s, tt in dips:
        if "SPOC" not in by[s] and "TESS-SPOC" not in by[s]:
            print("  sector", s, "no SPOC centre data")
            continue
        pr = "SPOC" if "SPOC" in by[s] else "TESS-SPOC"
        cols, _, _ = F.columns(by[s][pr])
        for i in "12":
            cols["CEN" + i] = cols["MOM_CENTR" + i] - cols["POS_CORR" + i]
        t, f = F.series(cols, F.clean_name(cols))
        _, x = F.series(cols, "CEN1", norm=False)
        tx, _ = F.series(cols, "CEN1", norm=False)
        ty, y = F.series(cols, "CEN2", norm=False)
        tb, bg = F.series(cols, "SAP_BKG", norm=False)
        z = F.strength(t, f, tt, d)
        B = F.strength(tb, bg, tt, d)
        m = (lambda a, b: a and b and f"column {-1e3 * a['depth']:+.2f} mpix ({-a['snr']:+.1f}), row {-1e3 * b['depth']:+.2f} mpix ({-b['snr']:+.1f})")(F.strength(tx, x, tt, d), F.strength(ty, y, tt, d))
        print(f"  sector {s} {pr} t={tt:.2f}: depth {z and ppm(z['depth'])} ppm, strength {z and round(z['snr'], 1)} | centre moves {m} | background strength {B and round(B['snr'], 1)}")
    T = np.array([t for _, t in dips])
    grid = np.exp(np.arange(np.log(1.), np.log(40.), .02 / (T[-1] - T[0])))
    best = []
    for P in grid:
        ph = (T / P) % 1
        one = min(np.max(np.abs((ph - q + .5) % 1 - .5)) * P for q in ph)
        best.append(one)
    best = np.array(best)
    k = np.argsort(best)[:400]
    seen = []
    for i in k:
        if all(abs(grid[i] - p) > .01 for p, _ in seen):
            seen.append((grid[i], best[i]))
    print("  one-period tries, every dip within this many days of one place:", [(round(p, 4), round(e, 3)) for p, e in seen[:8]])
    rng, n = np.random.default_rng(5), 0
    for _ in range(100):
        X = np.sort(T + rng.uniform(-5, 5, len(T)))
        ph = (X[None, :] / grid[::7, None]) % 1
        e = min(np.min(np.max(np.abs((ph - ph[:, [j]] + .5) % 1 - .5), axis=1) * grid[::7]) for j in range(len(X)))
        n += e <= best.min()
    print(f"  best spread {best.min():.3f} d. With the times moved at random by up to 5 d, {n} of 100 tries did as well or better (NOT USABLE: the rougher grid made it unfairly hard for chance to match, see explore_l5.py; "
          "a match means nothing unless this number is very small)")


def l2():
    star, sec, c, dh, dep, *_ = F.LEADS["L2"]
    r = json.loads((F.D / "L2.json").read_text())
    per = r["period"]
    e = F.eclipses(per, 1300, 4100)
    got = [o for o in r["others"]["real"] if min(abs(o["time"] - x) for x, _ in e) > .4]
    print(f"L2: {len(r['others']['real'])} strong dips, {len(got)} of them over 0.4 d from the pair's own eclipses:", [(o["sector"], round(o["time"], 2), round(o["snr"], 1)) for o in got][:40])


if __name__ == "__main__":
    l6()
    l5()
    l2()
