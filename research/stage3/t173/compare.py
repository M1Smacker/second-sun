r"""T173: Petrova against unmodified mono-cbp (0.1.9, commit 8d373b48) on the same planted planets and light. Rules: FAIR-RULES-2026-12-01.md.
Modes (each refuses to run twice):
  selftest                    made-up events only, any environment
  prep g2 | prep g3           Petrova's environment: writes the shared light, and Petrova's own events, to data/t173-2026-12-01/<camp>/
  mono                        mono-cbp's environment: reads that light and writes mono-cbp's events (offline; no model file)
  report                      prints totals once
Nothing about one star, event or planet is printed. No G1, no hold-out; T175 example stars are left out without being named."""
import collections, csv, glob, hashlib, json, math, os, pathlib, sys, time

if len(sys.argv) > 1 and sys.argv[1] == "mono":        # before numpy and the network libraries load, also in worker processes
    os.environ["NUMBA_NUM_THREADS"] = "1"
    os.environ["MPLBACKEND"] = "Agg"
import numpy as np

ROOT = "D:/second-sun"
OUT = pathlib.Path(f"{ROOT}/data/t173-2026-12-01")
PKG = f"{ROOT}/data/mono-cbp-pkg-2026-12-01"
PER_BIN, SEED, LIMIT, FLOOR = 32, 2026120173, 7.0, 4.0
MERGE = 0.3                                            # days: the same moment in two products of one star-sector counts once


def tol(d):
    return 0.5 * d + 0.1                               # days; d is the planted crossing's length


def err_rule(f):
    d = np.diff(f)
    return 1.4826 * float(np.median(np.abs(d - np.median(d)))) / math.sqrt(2)


def sample():
    """planets and stars: 32 whole stars in each of the five period bins, in a fixed hash order, with today's brightness mix"""
    sys.path.insert(0, f"{ROOT}/research/stage3/rs056")
    import light_ceiling as L
    hidden = {int(json.load(open(p))["star"]) for p in glob.glob(f"{ROOT}/data/t175/truth-*.json")}      # never printed
    pc, keys, star, m, _, _ = L.buckets()
    by = collections.defaultdict(list)
    for k in keys:
        if star[k] not in hidden:
            by[pc[k]["bin"], k[0], star[k]].append(k)
    keep = {}
    for b in range(5):
        # a star is taken once, even if it is on both campaign lists
        seen, n = set(), 0
        for key in sorted((x for x in by if x[0] == b), key=lambda x: hashlib.sha256(f"T173|{x[2]}|{x[1]}".encode()).hexdigest()):
            if n == PER_BIN:
                break
            if key[2] in seen or any(s == key[2] for _, _, s in keep):
                continue
            seen.add(key[2])
            keep[key] = by[key]
            n += 1
    return keep, pc, m


# ---------------------------------------------------------------- 1. shared light and Petrova
def init(camp):
    sys.path.insert(0, f"{ROOT}/research/stage3/t176")
    from step_a import frozen
    global G
    G = frozen(camp)
    G["camp"] = camp


def masked(tic, p, plant):
    """the loaded light with the planets added, then safe windows and Petrova's eclipse cuts (what the frozen chain searches)"""
    S2, A, PM = G["S2"], G["A"], G["PM"]
    t, f, _, info = S2.load(p, info=True)
    f = f.copy()
    for c, d, depth in plant:
        f -= depth * np.clip((d / 2 - np.abs(t - c)) / (.1 * d), 0, 1)
    if info["needs_windows"]:
        sec, cam, ccd = A.head(pathlib.Path(p))
        nbw, nn = A.neighbour_windows(sec, cam, ccd, tic)
        own = next(iter(glob.glob(f"{ROOT}/data/{G['camp']}/{tic}/tess*-s{sec:04d}-{tic:016d}-*_lc.fits")), None)
        k = S2.in_windows(t, S2.good_windows(own)) if own else (S2.in_windows(t, nbw) if nn >= 2 else np.zeros(len(t), bool))
        t, f = t[k], f[k]
    if len(t) < 200:
        return None
    o = np.argsort(t, kind="stable")
    t, f = PM.mask_runs(t[o], f[o], A.PER.get(tic, []), tic)[:2]
    return (t, f) if len(t) >= 200 else None


def prep_star(args):
    tic, plants = args                                  # plants: {(prod, sec): {trial: [(c, d, depth)]}}
    from astropy.io import fits
    S2 = G["S2"]
    rows, light, why = [], {}, collections.Counter()
    for p in sorted(glob.glob(f"{ROOT}/data/{G['camp']}/{tic}/*.fits")):
        try:
            n = p.lower()
            prod = "QLP" if "qlp" in n else "TESS-SPOC" if "tess-spoc" in n else "SPOC"
            sec = int(fits.getheader(p, 0)["SECTOR"])
            base = masked(tic, p, [])
            if base is None:
                why["no usable light"] += 1
                continue
            err = err_rule(base[1])
            if not (np.isfinite(err) and err > 0):
                why["no error value"] += 1
                continue
            for trial, pl in [(None, [])] + sorted(plants.get((prod, sec), {}).items()):
                tf = base if trial is None else masked(tic, p, pl)
                if tf is None:
                    why["planted light not usable"] += 1
                    continue
                i = len(rows)
                light[f"t{i}"], light[f"f{i}"] = tf
                ev = {}
                for sign in (1, -1):
                    ev[str(sign)] = [(e["center"], e["dur_h"] / 24, e["snr"]) for e in S2.Prod(*tf, sign).events(FLOOR)]
                rows.append(dict(i=i, file=os.path.basename(p), prod=prod, sec=sec, trial=trial, err=err, plant=[(c, d) for c, d, _ in pl], petrova=ev))
        except Exception as e:
            why[f"error {type(e).__name__}"] += 1
    if rows:
        np.savez_compressed(OUT / G["camp"] / f"{tic}.npz", **light)
    return dict(tic=tic, rows=rows), why


def prep(camp):
    (OUT / camp).mkdir(parents=True, exist_ok=False)     # an existing folder means this has already been started
    keep, _, _ = sample()
    depth = {(t["campaign"], t["trial"]): t["depth_ppm"] * 1e-6 for t in json.load(open("D:/second-sun-astra/data/astra/006/planet-design.json"))["trials"]}
    want = {s: {int(k[1]) for k in ks} for (_, c, s), ks in keep.items() if c == camp}
    plants = {s: collections.defaultdict(lambda: collections.defaultdict(list)) for s in want}
    for l in open(f"{ROOT}/data/fable/f2/census-{camp}.jsonl", encoding="utf-8"):
        r = json.loads(l) if l.strip() else None
        if r and r["star"] in want:
            for x in r["crossings"]:
                if x["kind"] == "P" and x["trial"] in want[r["star"]]:
                    for fr in x["files"]:
                        if fr.get("st") == "ok":
                            plants[r["star"]][fr["prod"], fr["sec"]][x["trial"]].append((x["c"], x["d"], depth[camp, x["trial"]]))
    todo = [(s, {k: dict(v) for k, v in d.items()}) for s, d in sorted(plants.items())]
    import multiprocessing as mp
    got, why = [], collections.Counter()
    with mp.Pool(4, initializer=init, initargs=(camp,)) as pool:
        for i, (r, w) in enumerate(pool.imap_unordered(prep_star, todo)):
            got.append(r)
            why += w
            print(camp, i + 1, "of", len(todo), flush=True)
    (OUT / f"petrova-{camp}.json").write_text(json.dumps(dict(stars=got, why=why)), encoding="utf-8")
    print(camp, "prepared; no score is printed", flush=True)


# ---------------------------------------------------------------- 2. mono-cbp
def mono_init(tmp):
    import logging, socket, warnings
    def blocked(*a, **k):
        raise OSError("network blocked")
    socket.create_connection = socket.getaddrinfo = blocked
    d = pathlib.Path(tmp) / str(os.getpid())
    d.mkdir()
    for k in ("TMP", "TEMP", "HOME", "USERPROFILE", "XDG_CACHE_HOME", "XDG_CONFIG_HOME", "MPLCONFIGDIR"):
        os.environ[k] = str(d)
    sys.path.insert(0, PKG)
    warnings.filterwarnings("ignore")
    from mono_cbp import TransitFinder
    from mono_cbp.config import get_default_config
    logging.disable(logging.CRITICAL)
    assert str(pathlib.Path(sys.modules["mono_cbp"].__file__).resolve()).lower().startswith(str(pathlib.Path(PKG).resolve()).lower())
    cfg = get_default_config()
    cfg["transit_finding"]["generate_event_snippets"] = cfg["transit_finding"]["save_event_snippets"] = False
    global M
    M = dict(dir=d, n=0, TF=TransitFinder, cfg=cfg)


def mono_events(t, f, err):
    M["n"] += 1
    p = M["dir"] / f"TIC_{M['n']}_01.npz"
    np.savez(p, time=t, flux=f, flux_err=np.full(len(t), err))
    tf = M["TF"](catalogue=None, sector_times=None, config=M["cfg"])
    try:
        tf.process_file(str(p))
    finally:
        try:
            p.unlink()                                  # mono-cbp may still hold the file on Windows; the folder is removed at the end
        except OSError:
            pass
    R = tf.results
    ev = [(float(a), float(b), float(c), int(d)) for a, b, c, d in zip(R["event_times"], R["event_durations"], R["event_snrs"], R["det_dependence"])]
    bad = sum(not (np.isfinite(e[0]) and np.isfinite(e[2])) for e in ev)
    return [e for e in ev if np.isfinite(e[0]) and np.isfinite(e[2])], bad


def mono_star(args):
    camp, tic, rows = args
    z = np.load(OUT / camp / f"{tic}.npz")
    out, why = [], collections.Counter()
    for r in rows:
        ev = {}
        for sign in (1, -1):
            f = z[f"f{r['i']}"]
            try:
                ev[str(sign)], bad = mono_events(z[f"t{r['i']}"], f if sign == 1 else 2 - f, r["err"])
                why["events without a time or strength"] += bad
            except Exception as e:
                ev[str(sign)] = None
                why[f"error {type(e).__name__}: {str(e)[:60]}"] += 1
        out.append(dict(i=r["i"], mono=ev))
    return dict(camp=camp, tic=tic, rows=out), why


def mono():
    import multiprocessing as mp, shutil
    lock = OUT / "mono-started.txt"
    if lock.exists():
        sys.exit("mono-cbp has already been started once")
    todo = [(c, s["tic"], s["rows"]) for c in ("g2", "g3") for s in json.loads((OUT / f"petrova-{c}.json").read_text(encoding="utf-8"))["stars"] if s["rows"]]
    lock.write_text(time.ctime())
    tmp = OUT / "tmp"
    tmp.mkdir()
    todo.sort(key=lambda x: -len(x[2]))
    got, why, n = [], collections.Counter(), sum(len(x[2]) for x in todo)
    done = 0
    with mp.Pool(6, initializer=mono_init, initargs=(str(tmp),)) as pool:
        for r, w in pool.imap_unordered(mono_star, todo):
            got.append(r)
            why += w
            done += len(r["rows"])
            print(len(got), "of", len(todo), "stars;", done, "of", n, "light curves", flush=True)
    (OUT / "mono.json").write_text(json.dumps(dict(stars=got, why=why)), encoding="utf-8")
    shutil.rmtree(tmp, ignore_errors=True)
    print("mono-cbp finished; no score is printed", flush=True)


# ---------------------------------------------------------------- 3. one scorer for both tools
def cut_main(e):
    return e[1] <= 1 and (len(e) < 4 or e[3] == 0)


def cut_none(e):
    return True


def alarms(rows, tool, sign, cut):
    """strengths of the events in untouched light; one per moment in each star-sector, whichever product shows it (strongest kept)"""
    g = collections.defaultdict(list)
    for r in rows:
        if r["trial"] is None and r[tool][sign] is not None:
            g[r["star"], r["sec"]] += [e for e in r[tool][sign] if cut(e)]
    out = []
    for ev in g.values():
        kept = []
        for e in sorted(ev, key=lambda x: -x[2]):
            if all(abs(e[0] - k[0]) > MERGE for k in kept):
                kept.append(e)
        out += [e[2] for e in kept]
    return np.array(sorted(out))


def limit_for(real, up, nr, nu):
    """the lowest limit with at most nr real and nu upside-down alarms (an event counts if its strength is at or above the limit)"""
    for x in sorted({-math.inf, *real, *up}):
        x = float(x)
        if (real >= x).sum() <= nr and (up >= x).sum() <= nu:
            return x
    top = max([*real, *up])
    return float(np.nextafter(top, math.inf))


def found(rows, tool, sign, cut, limit):
    """planets with an event at a planted crossing that was not there, in the same file and the same direction, without the planet"""
    base = {(r["star"], r["file"]): r for r in rows if r["trial"] is None}
    hit = set()
    for r in rows:
        if r["trial"] is None or r[tool][sign] is None:
            continue
        b = base.get((r["star"], r["file"]))
        if b is None or b[tool][sign] is None:           # without its own untouched check, a match does not count
            continue
        for c, d in r["plant"]:
            near = lambda ev: any(abs(e[0] - c) <= tol(d) and e[2] >= limit and cut(e) for e in ev)
            if near(r[tool][sign]) and not near(b[tool][sign]):
                hit.add((r["camp"], r["trial"]))
    return hit


def verdict(diff, lo, hi, planets, stars, bump_p, bump_m, missing):
    if planets < 100 or stars < 60 or max(bump_p, bump_m) > 0.10 or missing > 0.05:
        return "NOT TESTED"
    if diff >= 10 and lo > 0:
        return "USEFUL DIFFERENCE"
    return "NOT A ROUTE (mono-cbp is worse)" if hi < 0 else "NOT A ROUTE"


def report():
    if (OUT / "report-done.txt").exists():
        sys.exit("already reported")
    keep, pc, m = sample()
    rows, why = [], collections.Counter()
    mono_rows = {}
    j = json.loads((OUT / "mono.json").read_text(encoding="utf-8"))
    why += collections.Counter(j["why"])
    prep_errors = 0
    for s in j["stars"]:
        for r in s["rows"]:
            mono_rows[s["camp"], s["tic"], r["i"]] = r["mono"]
    for c in ("g2", "g3"):
        p = json.loads((OUT / f"petrova-{c}.json").read_text(encoding="utf-8"))
        why += collections.Counter(p["why"])
        prep_errors += sum(v for k, v in p["why"].items() if k.startswith("error"))
        for s in p["stars"]:
            for r in s["rows"]:
                rows.append({**r, "camp": c, "star": s["tic"], "mono": mono_rows.get((c, s["tic"], r["i"]), {"1": None, "-1": None})})
    (OUT / "report-done.txt").write_text(time.ctime())
    missing = np.mean([r["mono"][s] is None for r in rows for s in ("1", "-1")])
    planets = {k: key for key, ks in keep.items() for k in ks}                       # (campaign, trial) -> (bin, campaign, star)
    planets = {(k[0], int(k[1])): v for k, v in planets.items()}
    mag = {(k[0], int(k[1])): m[k] for ks in keep.values() for k in ks}
    stars = sorted({v[2] for v in planets.values()})
    prep_missing = prep_errors / (sum(r["trial"] is None for r in rows) + prep_errors)
    no_light = len(set(planets) - {(r["camp"], r["trial"]) for r in rows if r["trial"] is not None})
    print("problems:", dict(why) or "none", f"| light curves mono-cbp could not finish: {100 * missing:.2f}%; files Petrova's preparation could not read: {100 * prep_missing:.2f}%")
    print(f"planets with no usable planted light (kept in the total, missed by both): {no_light}")
    print(f"planets {len(planets)}, stars {len(stars)}, light curves {len(rows)} ({sum(r['trial'] is None for r in rows)} untouched), each run both ways")

    def score(hit, ks=None):
        ks = planets if ks is None else ks
        v = [np.mean([k in hit for k in ks if planets[k][0] == b]) for b in range(5) if any(planets[k][0] == b for k in ks)]
        return 100 * float(np.mean(v))

    P0, P1 = alarms(rows, "petrova", "1", cut_none), alarms(rows, "petrova", "-1", cut_none)
    nr, nu = int((P0 >= LIMIT).sum()), int((P1 >= LIMIT).sum())
    hp, bp = found(rows, "petrova", "1", cut_none, LIMIT), found(rows, "petrova", "-1", cut_none, LIMIT)
    print(f"Petrova at 7, before its tier checks: alarms {nr} real, {nu} upside-down; planets found {score(hp):.1f}%; planted bumps 'found' {100 * len(bp) / len(planets):.1f}%")
    results = {}
    for name, cut in (("MAIN: the code's own length and dependence cuts", cut_main), ("side: no cuts", cut_none)):
        A0, A1 = alarms(rows, "mono", "1", cut), alarms(rows, "mono", "-1", cut)
        lim = limit_for(A0, A1, nr, nu)
        hm, bm = found(rows, "mono", "1", cut, lim), found(rows, "mono", "-1", cut, lim)
        per = collections.defaultdict(list)
        for k, v in planets.items():
            per[v[2]].append((v[0], (k in hm) - (k in hp)))
        r, n = np.random.default_rng(SEED), len(stars)
        boot = []
        for _ in range(4000):
            s = collections.defaultdict(list)
            for i in r.integers(0, n, n):
                for b, x in per[stars[i]]:
                    s[b].append(x)
            if len(s) == 5:
                boot.append(100 * np.mean([np.mean(x) for x in s.values()]))
        diff, lo, hi = score(hm) - score(hp), *np.quantile(boot, [.025, .975])
        results[name] = hm, diff, lo, hi, len(bm) / len(planets)
        print(f"\n{name}: limit {lim:.2f}{' (BELOW the authors suggested 5)' if lim < 5 else ''}; alarms {int((A0 >= lim).sum())} real, {int((A1 >= lim).sum())} upside-down")
        print(f"  planets found {score(hm):.1f}%; difference from Petrova {diff:+.1f} points ({lo:+.1f} to {hi:+.1f}); planted bumps 'found' {100 * len(bm) / len(planets):.1f}%")
        print(f"  found by both {len(hm & hp)}, only Petrova {len(hp - hm)}, only mono-cbp {len(hm - hp)}, neither {len(set(planets) - hm - hp)}")
        if cut is cut_main:
            suggested = found(rows, "mono", "1", cut, 5.0)
            print(f"  for scale, at the authors' own limit of 5: alarms {int((A0 >= 5).sum())} real, {int((A1 >= 5).sum())} upside-down; planets found {score(suggested):.1f}% (unequal alarms)")
    hm = results["MAIN: the code's own length and dependence cuts"][0]
    dur, noise, perb = collections.defaultdict(list), {}, collections.defaultdict(list)
    for r in rows:
        if r["trial"] is None:
            perb[r["star"]].append(r["err"])
        else:
            dur[r["camp"], r["trial"]] += [d for _, d in r["plant"]]
    med = np.median([np.median(x) for x in perb.values()])
    print("\nSplits of the main run (they decide nothing): planets | Petrova % | mono-cbp %")
    for lab, f in (("T under 12", lambda k: mag[k] < 12), ("T 12 to 14", lambda k: mag[k] >= 12), *[(f"period bin {b + 1} of 5", lambda k, b=b: planets[k][0] == b) for b in range(5)],
                   ("dips under 10 h (middle)", lambda k: k in dur and np.median(dur[k]) < 10 / 24), ("dips of 10 h or longer", lambda k: k in dur and np.median(dur[k]) >= 10 / 24),
                   ("fast noise below the middle star", lambda k: np.median(perb[planets[k][2]] or [np.inf]) < med), ("fast noise at or above it", lambda k: np.median(perb[planets[k][2]] or [np.inf]) >= med)):
        ks = [k for k in planets if f(k)]
        if len(ks) >= 10:
            print(f"  {lab}: {len(ks)} | {100 * np.mean([k in hp for k in ks]):.1f} | {100 * np.mean([k in hm for k in ks]):.1f}")
    for lab, f in (("QLP, Sectors 1 to 93", lambda r: r["prod"] == "QLP" and r["sec"] < 94), ("QLP, Sector 94 on (FIX 110)", lambda r: r["prod"] == "QLP" and r["sec"] >= 94),
                   ("TESS-SPOC", lambda r: r["prod"] == "TESS-SPOC"), ("SPOC", lambda r: r["prod"] == "SPOC")):
        sub = [r for r in rows if f(r)]
        ks = {(r["camp"], r["trial"]) for r in sub if r["trial"] is not None}
        if len(ks) >= 10:
            A0, A1 = alarms(sub, "mono", "1", cut_main), alarms(sub, "mono", "-1", cut_main)
            Q0, Q1 = alarms(sub, "petrova", "1", cut_none), alarms(sub, "petrova", "-1", cut_none)
            lim = limit_for(A0, A1, int((Q0 >= LIMIT).sum()), int((Q1 >= LIMIT).sum()))
            print(f"  only {lab} light (its own equal alarms): {len(ks)} | {100 * len(found(sub, 'petrova', '1', cut_none, LIMIT)) / len(ks):.1f} | {100 * len(found(sub, 'mono', '1', cut_main, lim)) / len(ks):.1f}")
    _, diff, lo, hi, bump = results["MAIN: the code's own length and dependence cuts"]
    print("\nVERDICT:", verdict(diff, lo, hi, len(planets), len(stars), len(bp) / len(planets), bump, max(missing, prep_missing)))


def selftest():
    def row(star, sec, file, trial, plant, ev, rev=(), camp="g2"):
        return dict(star=star, sec=sec, file=file, trial=trial, plant=plant, camp=camp, petrova={"1": list(ev), "-1": list(rev)}, mono={"1": list(ev), "-1": list(rev)})
    d = 0.4                                             # so events match within 0.3 days
    R = [row(1, 5, "a", None, [], [(10, .4, 9.0), (20, .4, 6.0)], [(15, .4, 8.0)]), row(1, 5, "b", None, [], [(10.2, .4, 7.5)]),
         row(1, 6, "c", None, [], [(10.2, .4, 7.5)]),
         row(1, 5, "a", 1, [(12, d)], [(12.29, .4, 8.0)]),                      # a true find
         row(1, 5, "a", 2, [(10.1, d)], [(10.0, .4, 12.0)]),                    # an event was already there
         row(1, 5, "b", 3, [(12, d)], [(12.0, .4, 6.9)]), row(1, 6, "c", 3, [(12, d)], [(12.0, .4, 7.0)]),   # found once, in the second product
         row(1, 5, "a", 4, [(12, d)], [(12.31, .4, 20.0)]),                     # too far away
         row(1, 5, "a", 5, [(12, d)], [], [(12.0, .4, 9.0)]),                   # upside-down only
         row(1, 5, "zz", 6, [(12, d)], [(12.0, .4, 9.0)]),                      # no untouched check
         row(1, 5, "a", 1, [(12, d)], [(12.0, .4, 1.0)], camp="g3")]
    a = alarms(R, "petrova", "1", cut_none)
    F = found(R, "petrova", "1", cut_none, 7.0)
    none = [dict(r, mono={"1": None, "-1": None}) for r in R]
    c = [(0, .9, 5., 0), (0, 1.1, 5., 0), (0, .9, 5., 1)]
    r = np.random.default_rng(1)
    chk = [("the same moment in two products counts once, other sectors count", list(a) == [6.0, 7.5, 9.0]), ("only true finds count", F == {("g2", 1), ("g2", 3)}),
           ("the bump control reads the upside-down events", found(R, "petrova", "-1", cut_none, 7.0) == {("g2", 5)}),
           ("a planet in two files counts once", sum(k[1] == 3 for k in F) == 1),
           ("a tool without results finds nothing and has no alarms", found(none, "mono", "1", cut_none, 0) == set() and len(alarms(none, "mono", "1", cut_none)) == 0),
           ("the limit respects both alarm counts", limit_for(np.array([1., 2, 3, 4]), np.array([1., 2, 5]), 2, 1) == 3.0),
           ("the upside-down count alone can raise it", limit_for(np.array([1., 2]), np.array([3., 4, 5]), 9, 1) == 5.0),
           ("equal strengths cannot pass one too many", limit_for(np.array([3., 3, 3]), np.array([]), 2, 0) > 3.0),
           ("no alarms allowed", limit_for(np.array([3.]), np.array([4.]), 0, 0) > 4.0), ("no limit when every event fits", limit_for(np.array([3.]), np.array([4.]), 1, 1) == -math.inf),
           ("mono-cbp's cuts", [cut_main(x) for x in c] == [True, False, False]), ("Petrova's events pass without a dependence flag", cut_main((0, .5, 9.0))),
           ("the error rule finds the noise", abs(err_rule(1 + r.normal(0, 1e-3, 20000) + 5e-3 * np.sin(np.arange(20000) / 500)) / 1e-3 - 1) < .03),
           ("the error rule gives the same for upside-down light", abs(err_rule(x := 1 + r.normal(0, 1e-3, 999)) - err_rule(2 - x)) < 1e-12),
           ("verdicts", [verdict(12, 2, 20, 200, 150, .02, .03, 0), verdict(9.9, 2, 20, 200, 150, .02, .03, 0), verdict(12, -1, 20, 200, 150, .02, .03, 0),
                         verdict(-8, -12, -2, 200, 150, 0, 0, 0), verdict(12, 2, 20, 99, 150, 0, 0, 0), verdict(12, 2, 20, 200, 59, 0, 0, 0), verdict(12, 2, 20, 200, 150, .11, 0, 0),
                         verdict(12, 2, 20, 200, 150, 0, .11, 0), verdict(12, 2, 20, 200, 150, 0, 0, .06)] ==
            ["USEFUL DIFFERENCE", "NOT A ROUTE", "NOT A ROUTE", "NOT A ROUTE (mono-cbp is worse)"] + ["NOT TESTED"] * 5)]
    for n, ok in chk:
        print("pass" if ok else "FAIL", "|", n)
    sys.exit(0 if all(ok for _, ok in chk) else 1)


if __name__ == "__main__":
    {"selftest": selftest, "prep": lambda: prep(sys.argv[2]), "mono": mono, "report": report}[sys.argv[1]]()
