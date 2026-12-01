r"""T173 separate recount (Claude, 1 Dec 2026; Codex has no cap, so this is a second script, not a second person). Committed before any real score.
It does not use compare.py's scorer, limit, merge, sample or bootstrap code. It rebuilds each one in another way from the same saved files.
  dry    made-up events in a new temp folder: runs compare.report() AND this recount, and both must agree. It also changes one thing at a time, and each change must be noticed.
  real   after compare.py's report was saved to report.out.txt: does the recount agree? (It prints totals only.)
The planet list is shared input (RS-056's buckets()). The choice of stars is rebuilt here."""
import collections, contextlib, glob, hashlib, importlib, io, json, os, pathlib, re, shutil, sys
import numpy as np

ROOT = pathlib.Path("D:/second-sun")
REAL = ROOT / "data/t173-2026-12-01"
MAIN = "MAIN"


def choose():
    """(campaign, trial) -> (bin, star): a walk through all the stars in hash order, filling each period bin in turn"""
    sys.path.insert(0, str(ROOT / "research/stage3/rs056"))
    import light_ceiling as L
    hidden = [int(json.loads(pathlib.Path(p).read_text())["star"]) for p in glob.glob(str(ROOT / "data/t175/truth-*.json"))]   # never printed
    pc, keys, star, _, _, _ = L.buckets()
    planets = [(pc[k]["bin"], k[0], int(star[k]), int(k[1])) for k in keys if int(star[k]) not in hidden]
    used, out = set(), {}
    for b in sorted({p[0] for p in planets}):
        pairs = sorted({(p[1], p[2]) for p in planets if p[0] == b}, key=lambda x: hashlib.sha256(f"T173|{x[1]}|{x[0]}".encode()).digest())
        mine = []
        for c, s in pairs:
            if s in used:
                continue
            used.add(s)
            mine.append((c, s))
            if len(mine) == 32:
                break
        for c, s in mine:
            for p in planets:
                if p[:3] == (b, c, s):
                    out[c, p[3]] = (b, s)
    return out


def load(folder):
    R = []
    mono = json.loads((folder / "mono.json").read_text(encoding="utf-8"))["stars"]
    m = {(s["camp"], s["tic"], r["i"]): r["mono"] for s in mono for r in s["rows"]}
    prep_err = 0
    for c in ("g2", "g3"):
        j = json.loads((folder / f"petrova-{c}.json").read_text(encoding="utf-8"))
        prep_err += sum(v for k, v in j["why"].items() if k.startswith("error"))
        for s in j["stars"]:
            for r in s["rows"]:
                ev = m.get((c, s["tic"], r["i"]))
                for tool, e in (("p", r["petrova"]), ("m", ev)):
                    for way in ("1", "-1"):
                        R.append(dict(tool=tool, way=way, camp=c, star=s["tic"], sec=r["sec"], file=r["file"], trial=r["trial"], plant=r["plant"],
                                      ev=None if e is None or e[way] is None else np.array([list(x)[:4] + [0] * (4 - len(x)) for x in e[way]], float).reshape(-1, 4)))
    return R, prep_err


def strengths(R, tool, way, main):
    """untouched events, with the same moment in one star-sector counted once: repeatedly take the strongest event left and drop everything within 0.3 days"""
    g = collections.defaultdict(list)
    for r in R:
        if r["tool"] == tool and r["way"] == way and r["trial"] is None and r["ev"] is not None and len(r["ev"]):
            e = r["ev"]
            g[r["star"], r["sec"]].append(e[(e[:, 1] <= 1) & (e[:, 3] == 0)] if main else e)
    out = []
    for parts in g.values():
        e = np.vstack(parts)
        while len(e):
            j = int(np.argmax(e[:, 2]))
            out.append(e[j, 2])
            e = e[np.abs(e[:, 0] - e[j, 0]) > 0.3]
    return np.sort(np.array(out))[::-1]                 # strongest first


def limit(a, b, na, nb):
    """the limit must be above the first event that would be one too many, in each direction"""
    must = max([x[n] for x, n in ((a, na), (b, nb)) if len(x) > n], default=None)
    if must is None:
        return -np.inf
    up = [x for x in np.concatenate([a, b]) if x > must]
    return float(min(up)) if up else float(np.nextafter(must, np.inf))


def planets(R, tool, way, main, lim):
    base, hits = {}, set()

    def near(e, c, d):
        k = (np.abs(e[:, 0] - c) <= d / 2 + 0.1) & (e[:, 2] >= lim)
        return bool((k & (e[:, 1] <= 1) & (e[:, 3] == 0)).any() if main else k.any())

    S = [r for r in R if r["tool"] == tool and r["way"] == way]
    for r in S:
        if r["trial"] is None:
            base[r["camp"], r["star"], r["file"]] = r["ev"]
    for r in S:
        b = base.get((r["camp"], r["star"], r["file"]))
        if r["trial"] is not None and r["ev"] is not None and b is not None:
            if any(near(r["ev"], c, d) and not near(b, c, d) for c, d in r["plant"]):
                hits.add((r["camp"], r["trial"]))
    return hits


def bin_mean(pl, hits):
    n, h = np.zeros(5), np.zeros(5)
    for k, (b, _) in pl.items():
        n[b] += 1
        h[b] += k in hits
    return 100 * float((h / n).mean())


def recount(folder, pl=None, R=None):
    pl = pl or choose()
    if R is None:
        R, prep_err = load(folder)
    else:
        R, prep_err = R
    P0, P1 = strengths(R, "p", "1", False), strengths(R, "p", "-1", False)
    nr, nu = int(np.sum(P0 >= 7)), int(np.sum(P1 >= 7))
    hp, bp = planets(R, "p", "1", False, 7), planets(R, "p", "-1", False, 7)
    lines = [f"planets {len(pl)}, stars {len({s for _, s in pl.values()})}",
             f"alarms {nr} real, {nu} upside-down; planets found {bin_mean(pl, hp):.1f}%; planted bumps 'found' {100 * len(bp) / len(pl):.1f}%"]
    mono = [r for r in R if r["tool"] == "m"]
    miss = sum(r["ev"] is None for r in mono) / len(mono)
    files = sum(r["trial"] is None and r["tool"] == "p" and r["way"] == "1" for r in R)
    pm = prep_err / (files + prep_err)
    out = {}
    for main in (True, False):
        A0, A1 = strengths(R, "m", "1", main), strengths(R, "m", "-1", main)
        lim = limit(A0, A1, nr, nu)
        hm, bm = planets(R, "m", "1", main, lim), planets(R, "m", "-1", main, lim)
        lines.append(f"limit {lim:.2f}")
        lines.append(f"alarms {int(np.sum(A0 >= lim))} real, {int(np.sum(A1 >= lim))} upside-down")
        lines.append(f"planets found {bin_mean(pl, hm):.1f}%; difference from Petrova {bin_mean(pl, hm) - bin_mean(pl, hp):+.1f} points")
        lines.append(f"planted bumps 'found' {100 * len(bm) / len(pl):.1f}%")
        lines.append(f"found by both {len(hm & hp)}, only Petrova {len(hp - hm)}, only mono-cbp {len(hm - hp)}, neither {len([k for k in pl if k not in hm and k not in hp])}")
        stars = sorted({s for _, s in pl.values()})
        at = {s: i for i, s in enumerate(stars)}
        n, x = np.zeros((len(stars), 5)), np.zeros((len(stars), 5))
        for k, (b, s) in pl.items():
            n[at[s], b] += 1
            x[at[s], b] += int(k in hm) - int(k in hp)
        w = np.random.default_rng(77).multinomial(len(stars), np.full(len(stars), 1 / len(stars)), size=20000)
        with np.errstate(invalid="ignore"):
            v = 100 * ((w @ x) / (w @ n)).mean(1)
        out[main] = (bin_mean(pl, hm) - bin_mean(pl, hp), *np.quantile(v[np.isfinite(v)], [.025, .975]), len(bm) / len(pl))
    d, lo, hi, bump = out[True]
    if len(pl) < 100 or len({s for _, s in pl.values()}) < 60 or max(bump, len(bp) / len(pl)) > .1 or max(miss, pm) > .05:
        ver = "NOT TESTED"
    else:
        ver = "USEFUL DIFFERENCE" if d >= 10 and lo > 0 else "NOT A ROUTE (mono-cbp is worse)" if hi < 0 else "NOT A ROUTE"
    lines.append(f"VERDICT: {ver}")
    return lines, [out[True][1:3], out[False][1:3]]


def agree(text, lines, cis, show=True):
    ok, pos = True, 0
    for l in lines:                                     # each line must appear, in order
        j = text.find(l, pos)
        good = j >= 0 and (not l.startswith("VERDICT") or text[j:].splitlines()[0] == l)
        ok &= good
        pos = j if good else pos
        if show:
            print("agrees" if good else "DIFFERS", "|", l)
    got = [(float(a), float(b)) for a, b in re.findall(r"points \(([+-][\d.]+) to ([+-][\d.]+)\)", text)]
    good = len(got) == len(cis) and all(abs(g[i] - c[i]) <= 1.0 for g, c in zip(got, cis) for i in (0, 1))
    if show:
        print("agrees" if good else "DIFFERS", "| intervals (within 1.0, as each bootstrap is random): report", got, "recount", [tuple(round(float(x), 1) for x in c) for c in cis])
    return ok and good


def fake(folder, pl, seed, gain):
    """made-up events for the real planet list: no light is opened. 'gain' is how much more often mono-cbp finds a planet."""
    r = np.random.default_rng(seed)
    by = collections.defaultdict(list)
    for (c, t), (b, s) in pl.items():
        by[c, s].append(t)
    (folder).mkdir(parents=True)
    P, Mo = {"g2": [], "g3": []}, []

    def ev(n, mono, top=3.0):
        e = [[float(r.uniform(0, 100)), float(r.uniform(.1, 1.2)), float(4 + r.exponential(top))] for _ in range(n)]
        return [x + [int(r.random() < .2)] for x in e] if mono else e

    for (c, s), trials in sorted(by.items()):
        rows, mrows = [], []
        for sec in (5, 6):
            for prod in ("QLP", "TESS-SPOC"):
                f = f"{s}-{sec}-{prod}"
                base = {k: {w: ev(r.poisson(2 if w == "1" else 1.5), k == "m") for w in ("1", "-1")} for k in "pm"}
                if prod == "TESS-SPOC" and rows:        # the same moment in the second product: must count once
                    for k in "pm":
                        prev = rows[-1]["petrova"] if k == "p" else mrows[-1]["mono"]
                        base[k] = {w: base[k][w] + [[x[0] + .1] + x[1:] for x in (prev or {w: []})[w] or []] for w in ("1", "-1")}
                add = [(None, [], base["p"], base["m"])]
                for t in trials:
                    cen, dur = float(r.uniform(0, 100)), float(r.uniform(.2, .8))
                    pe, me = {w: list(v) for w, v in base["p"].items()}, {w: list(v) for w, v in base["m"].items()}
                    if r.random() < .25:
                        pe["1"].append([cen + float(r.uniform(-.6, .6)), dur, float(5 + r.exponential(6))])
                    if r.random() < .25 + gain:
                        me["1"].append([cen + float(r.uniform(-.6, .6)), dur, float(5 + r.exponential(6)), 0])
                    if r.random() < .03:
                        me["-1"].append([cen, dur, float(5 + r.exponential(6)), 0])
                    add.append((t, [(cen, dur)], pe, me))
                for t, pt, pe, me in add:
                    i = len(rows)
                    rows.append(dict(i=i, file=f, prod=prod, sec=sec, trial=t, err=float(r.uniform(1e-4, 1e-3)), plant=pt, petrova=pe))
                    mrows.append(dict(i=i, mono={"1": None, "-1": None} if r.random() < .01 else me))
        P[c].append(dict(tic=s, rows=rows))
        Mo.append(dict(camp=c, tic=s, rows=mrows))
    for c in P:
        (folder / f"petrova-{c}.json").write_text(json.dumps(dict(stars=P[c], why={"error Fake": 1})))
    (folder / "mono.json").write_text(json.dumps(dict(stars=Mo, why={})))


def run_report(folder):
    sys.path.insert(0, str(ROOT / "research/stage3/t173"))
    C = importlib.import_module("compare")
    old, C.OUT = C.OUT, folder
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            C.report()
    finally:
        C.OUT = old
    return buf.getvalue()


def dry():
    """nothing here reads or writes the real test folder"""
    top = ROOT / "data" / f"t173-dry-{os.getpid()}"
    ok = True
    try:
        pl = choose()
        print("sample rebuilt:", len(pl), "planets,", len({s for _, s in pl.values()}), "stars")
        for name, seed, gain in (("equal tools", 1, 0.0), ("mono-cbp much better", 2, 0.6), ("mono-cbp worse", 3, -0.2)):
            folder = top / str(seed)
            fake(folder, pl, seed, gain)
            text = run_report(folder)
            lines, cis = recount(folder, pl)
            good = agree(text, lines, cis, show=False)
            ok &= good
            print("pass" if good else "FAIL", f"| {name}: compare.py and the recount agree | {lines[-1]}")
            if not good:
                agree(text, lines, cis)
            if seed == 2:
                # each change below must be noticed
                def broken(change):
                    R, e = load(folder)
                    change(R)
                    return not agree(text, *recount(folder, pl, (R, e)), show=False)

                def far(R):
                    for r in R:
                        r["plant"] = [(c, d + .2) for c, d in r["plant"]]

                def no_base(R):
                    for r in R:
                        if r["trial"] is None:
                            r["ev"] = r["ev"] if r["ev"] is None else r["ev"][:0]

                def no_flip(R):
                    a = {(r["tool"], r["camp"], r["star"], r["file"], r["trial"]): r for r in R if r["way"] == "1"}
                    for r in R:
                        if r["way"] == "-1" and r["trial"] is None:
                            r["ev"] = a[r["tool"], r["camp"], r["star"], r["file"], None]["ev"]

                def one_sec(R):
                    R[:] = [r for r in R if r["sec"] != 6]

                for what, ch in (("a wider matching distance", far), ("an empty untouched check", no_base), ("real light used as upside-down", no_flip), ("one sector missing", one_sec)):
                    seen = broken(ch)
                    ok &= seen
                    print("pass" if seen else "FAIL", "| the check notices:", what)
        try:
            run_report(top / "1")
            again = False
        except SystemExit:
            again = True
        ok &= again
        print("pass" if again else "FAIL", "| the made-up report refuses to run twice")
    finally:
        shutil.rmtree(top, ignore_errors=True)
    print("DRY RUN:", "PASS" if ok else "FAIL", "| real test folder exists:", REAL.exists())
    sys.exit(0 if ok else 1)


def real():
    text = (ROOT / "research/stage3/t173/report.out.txt").read_text(encoding="utf-8")
    ok = agree(text, *recount(REAL))
    print("RECOUNT:", "AGREES" if ok else "DIFFERS, so no result counts until the cause is found")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    {"dry": dry, "real": real}[sys.argv[1]]()
