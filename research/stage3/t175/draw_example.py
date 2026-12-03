r"""T175 part 2 (Claude, 1 Dec 2026): draw ONE missed planted planet, blind. Rules: PART2-PICKING-RULE-2026-12-01.md (committed first).
Writes data/t175/example-<group>-<n>.png and data/t175/truth-<group>-<n>.json. It NEVER prints the truth, a star, a sector or a day.
It refuses to overwrite an example. Read-only on the frozen chain; design stars only; same planting as data/fable/f2/x4_faint.py.
Check only (no picture, no light): ... draw_example.py check
Draw one:  .venv\Scripts\python.exe -I -B research\stage3\t175\draw_example.py bright 1"""
import collections, csv, glob, hashlib, json, math, os, pathlib, sys

ROOT = "D:/second-sun"
H = f"{ROOT}/data/fable"
A006 = "D:/second-sun-astra/data/astra/006"
OUT = pathlib.Path(f"{ROOT}/data/t175")
TAG = "T175-part2-2026-12-01"


def sha(*a):
    return hashlib.sha256("|".join([TAG, *map(str, a)]).encode()).hexdigest()


def pools():
    pc = {(p["camp"], int(p["trial"])): p for p in json.load(open(f"{H}/f2/planet-census.json"))}
    cls = {(r["campaign"], int(r["trial"])): r for r in json.load(open(f"{H}/f1/f1_trial_classes.json"))}
    rows = collections.defaultdict(list)
    for camp in ("g2", "g3"):
        for l in open(f"{H}/f2/x4-{camp}.jsonl", encoding="utf-8"):
            if l.strip():
                for x in json.loads(l)["rows"]:
                    if x["snr"] is not None:
                        rows[camp, int(x["trial"])].append(x)
    mag = {}
    with open(f"{ROOT}/targets/r1_targets.csv", encoding="utf-8-sig") as f:
        for r in csv.DictReader(l for l in f if not l.startswith("#")):
            if r["list"] in ("g2", "g3") and r["design_seen"] == "1":
                mag[r["list"], int(r["tic"])] = float(r["tmag"])
    keys = [k for k, p in pc.items() if p["inP"] and cls[k]["cat"] != "above"]
    star = {k: (k[0], int(cls[k]["star"])) for k in keys}
    m = {k: mag[star[k]] for k in keys}                      # a star outside the design list stops the script here
    best = {k: max(x["snr"] for x in rows[k]) for k in keys if rows.get(k)}
    miss = [k for k in keys if not pc[k]["found"] and k in best]
    P = dict(bright=[k for k in miss if m[k] < 12 and best[k] >= 7], faint=[k for k in miss if 12 <= m[k] < 14 and best[k] < 7])
    # the same group points as T175 part 1 (17.2 and 46.6) must come back
    for g, base, want in (("bright", [k for k in keys if m[k] < 12], 17.2), ("faint", [k for k in keys if 12 <= m[k] < 14], 46.6)):
        n, v = collections.Counter(pc[k]["bin"] for k in base), collections.Counter(pc[k]["bin"] for k in P[g])
        got = 100 * sum(v[b] / n[b] for b in range(5)) / 5
        assert len(keys) == 968 and abs(got - want) < 0.051, (g, len(keys), got)
    order = {}
    for g, ks in P.items():
        by = collections.defaultdict(list)
        for k in ks:
            by[star[k]].append(k)
        order[g] = [min(by[s], key=lambda k: sha(g, *s, k[1])) for s in sorted(by, key=lambda s: sha(g, *s))]
    return P, order, rows, star


def light(G, st, p, plant):
    """x4_faint.prep, but it also returns the light in the safe windows before the eclipse mask"""
    np, S2, A, PM = (G[k] for k in ("np", "S2", "A", "PM"))
    t, f, _, info = S2.load(p, info=True)
    f = f.copy()
    for c, d, depth in plant:
        f -= depth * np.clip((d / 2 - np.abs(t - c)) / (.1 * d), 0, 1)
    if info["needs_windows"]:
        sec, cam, ccd = A.head(pathlib.Path(p))
        nbw, nn = A.neighbour_windows(sec, cam, ccd, st)
        own = next(iter(glob.glob(f"{ROOT}/data/{G['camp']}/{st}/tess*-s{sec:04d}-{st:016d}-*_lc.fits")), None)
        if own:
            k = S2.in_windows(t, S2.good_windows(own))
        elif nn >= 2:
            k = S2.in_windows(t, nbw)
        else:
            return None
        t, f = t[k], f[k]
    if len(t) < 200:
        return None
    tm, fm = PM.mask_runs(t, f, A.PER.get(st, []), st)[:2]
    return (t, f, tm, fm) if len(tm) >= 200 else None


def replay(k, st, x):
    camp, trial = k
    sys.path.insert(0, f"{H}/f2")
    import x4_faint as X
    X.HERE = f"{H}/f2"
    depth = next(t["depth_ppm"] for t in json.load(open(A006 + "/planet-design.json"))["trials"]
                 if t["campaign"] == camp and int(t["trial"]) == trial) * 1e-6
    plant = []
    for l in open(f"{H}/f2/census-{camp}.jsonl", encoding="utf-8"):
        if l.strip():
            r = json.loads(l)
            if int(r["star"]) == st:
                plant += [(c["c"], c["d"], depth) for c in r["crossings"] if c["kind"] == "P" and int(c["trial"]) == trial
                          for fr in c["files"] if fr["st"] == "ok" and fr["prod"] == x["prod"] and fr["sec"] == x["sec"]]
    if not plant:
        return "no planted crossing on file"
    X.init(camp)
    np, S2, fits = X.G["np"], X.G["S2"], X.G["fits"]
    for p in sorted(glob.glob(f"{ROOT}/data/{camp}/{st}/*.fits")):
        name = os.path.basename(p).lower()
        prod = "QLP" if "qlp" in name else "TESS-SPOC" if "tess-spoc" in name else "SPOC"
        if prod != x["prod"] or fits.getheader(p, 0).get("SECTOR") != x["sec"]:
            continue
        got = light(X.G, st, p, plant)
        if got is None:
            continue
        pr = S2.Prod(got[2], got[3])
        v = pr.snr_near_any(x["c"])
        if math.isfinite(v) and abs(v - x["snr"]) <= 0.02:
            return np, got, pr, plant, float(v)
    return "file not replayed, or the score differs by more than 0.02"


def draw(np, got, pr, title, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    t, f, tm, fm = got
    t0 = float(t.min())
    n = max(1, math.ceil((float(t.max()) - t0) / 7))
    cut = ~np.isin(t, tm)
    gap = np.flatnonzero(np.diff(np.flatnonzero(cut)) > 1)
    idx = np.split(np.flatnonzero(cut), gap + 1) if cut.any() else []
    med = float(np.nanmedian(fm))
    show = (f / med - 1) * 1e3
    a = np.nanpercentile((fm / med - 1) * 1e3, [0.1, 99.9])          # scale from the light left after the mask, never from the planted dip
    good = np.isfinite(pr.bf)
    s = (pr.bf - 1) * 1e3
    b = np.nanpercentile(s[good], [0.1, 99.9])
    lim = [(q[0] - 0.35 * (q[1] - q[0]), q[1] + 0.25 * (q[1] - q[0])) for q in (a, b)]
    # Ahmed 3 Dec 2026, 8:16 pm: whole picture without scrolling; one column per week, before smoothing above after
    fig, ax = plt.subplots(2, n, figsize=(5.2 * n, 7.4), constrained_layout=True, squeeze=False)
    fig.suptitle(title, fontsize=15)
    for i in range(n):
        for j in (0, 1):
            q = ax[j][i]
            for r in idx:
                q.axvspan(t[r[0]] - t0, t[r[-1]] - t0, color="0.85", lw=0)
            if j == 0:
                q.plot(t - t0, show, ".", ms=2.5, color="0.25")
            else:
                q.plot(pr.bt[good] - t0, s[good], ".", ms=3.5, color="#1f5fa8")
            q.set_xlim(7 * i, 7 * (i + 1))
            q.set_ylim(*lim[j])
            q.set_xticks(np.arange(7 * i, 7 * (i + 1) + 0.01, 0.5), minor=True)
            q.tick_params(labelsize=10)
            q.set_xticks(range(7 * i, 7 * (i + 1) + 1))
            q.grid(alpha=0.25)
            q.set_title(("Before smoothing" if j == 0 else "After smoothing (Petrova scores this)") + f", days {7 * i} to {7 * (i + 1)}", fontsize=11, loc="left")
            if i == 0:
                q.set_ylabel("parts per thousand")
    fig.supxlabel("Days from the start. Grey = cut as a stellar eclipse (never the planet).", fontsize=12)
    fig.savefig(path, dpi=110)
    plt.close(fig)


def main():
    P, order, rows, star = pools()
    print("CHECK ok: T175 part 1 comes back (17.2 bright held, 46.6 faint too faint)")
    print("planets and stars:", {g: (len(P[g]), len(order[g])) for g in P})
    if sys.argv[1:] == ["check"]:
        return
    if sys.argv[1] == "redraw":                               # same example, new layout only (Ahmed 3 Dec 8:16 pm); never re-picks, never prints the truth
        g, n = sys.argv[2], int(sys.argv[3])
        pic, truth = OUT / f"example-{g}-{n}.png", OUT / f"truth-{g}-{n}.json"
        tr = json.load(open(truth, encoding="utf-8"))
        k = (tr["camp"], int(tr["trial"]))
        got = replay(k, star[k][1], tr["crossing"])
        assert not isinstance(got, str) and abs(got[4] - tr["replayed"]) < 0.01, "replay differs from the saved example"
        names = dict(bright="bright star: Petrova saw this planet, then held it back", faint="faint star: too faint for Petrova's limit")
        draw(got[0], got[1], got[2], f"Example {g} {n}: {names[g]}", pic)
        print(f"redrawn: {pic.name} (same example, new layout)")
        return
    g, n = sys.argv[1], int(sys.argv[2])
    assert g in order and 1 <= n <= 3, "group must be bright or faint, and the number 1 to 3"
    pic, truth = OUT / f"example-{g}-{n}.png", OUT / f"truth-{g}-{n}.json"
    if pic.exists() or truth.exists():
        sys.exit("this example already exists: it is never drawn again")
    if n > 1 and not (OUT / f"truth-{g}-{n - 1}.json").exists():
        sys.exit("draw the earlier example in this group first")
    OUT.mkdir(parents=True, exist_ok=True)
    start = json.load(open(OUT / f"truth-{g}-{n - 1}.json"))["place"] + 1 if n > 1 else 0
    skipped = collections.Counter()
    for place in range(start, len(order[g])):
        k = order[g][place]
        x = min(rows[k], key=lambda r: (-r["snr"], r["sec"], r["prod"]))
        try:
            got = replay(k, star[k][1], x)
        except Exception as e:                                # only the kind of error is printed: its text could name the star
            got = f"error {type(e).__name__}"
        if isinstance(got, str):
            skipped[got] += 1
            if sum(skipped.values()) >= 5:
                sys.exit(f"STOP: five in a row could not be replayed, so check the script first: {dict(skipped)}")
            continue
        np, lt, pr, plant, v = got
        t0 = float(lt[0].min())
        names = dict(bright="bright star: Petrova saw this planet, then held it back", faint="faint star: too faint for Petrova's limit")
        draw(np, lt, pr, f"Example {g} {n}: {names[g]}", pic)
        truth.write_text(json.dumps(dict(place=place, camp=k[0], trial=k[1], star=star[k][1], crossing=x, replayed=round(v, 3), t0=t0, skipped=dict(skipped),
                                         planted=[dict(day=round(c - t0, 3), hours=round(24 * d, 2), depth_ppm=round(1e6 * dep)) for c, d, dep in plant])), encoding="utf-8")
        print(f"drawn: {pic.name}; the replayed score is within 0.02 of the saved one; skipped before it: {dict(skipped) or 'none'}")
        return
    sys.exit(f"no example left: {dict(skipped)}")


if __name__ == "__main__":
    main()
