r"""First-key recount of Codex 035b's real-star validation (Claude, written 30 Nov 2026, 2:25 am, before any real result existed).

Imports nothing from Codex. Reads its sample, file list, frozen truth counts and per-star results, and:
  1. recounts covered primary eclipses per star from the FITS time and quality columns (catalogue period and epoch; an eclipse counts
     when a quality-zero 2-minute exposure contains its centre; cycle numbers united across sectors), and compares with the frozen counts;
  2. checks that the truth file is older than every result file, and that every result names that exact truth file (sha256);
  3. recounts the fixed marks per band on stars with at least 3 covered eclipses, failed fits included: period within 0.1% for at least
     85% of them; half or double period for under 5%; every star with exactly 1 covered eclipse flagged single_eclipse with no period;
  4. compares with Codex's validation.json.
Stars without light are never dropped silently: their number is printed, and a band with any such star or any unfinished star is
PARTIAL, whatever its gates say. Marks come from brief 035 and are never changed here.
Run: .venv\Scripts\python.exe -I -B research\stage3\census_union\recount_035b.py [--selftest]
"""
import hashlib, json, pathlib, sys
import numpy as np

ROOT = pathlib.Path(r"D:\second-sun")
OLD, OUT = ROOT / "data/astra/035", ROOT / "data/astra/035b"
TOL, NEED, ALIAS = 1e-3, 0.85, 0.05


def cycles(t, dt, period, epoch):
    """Cycle numbers whose centre lies inside one of the exposures (mid-times t, length dt)."""
    if not len(t):
        return set()
    k = np.arange(np.floor((t.min() - epoch) / period) - 1, np.ceil((t.max() - epoch) / period) + 2)
    c = epoch + k * period
    s = np.sort(t)
    i = np.clip(np.searchsorted(s, c), 1, len(s) - 1) if len(s) > 1 else np.zeros(len(c), int)
    gap = np.abs(s[i] - c) if len(s) == 1 else np.minimum(np.abs(s[i] - c), np.abs(s[i - 1] - c))
    return {int(x) for x in k[gap <= dt / 2]}


def near(value, target):
    return value is not None and abs(value / target - 1) <= TOL


def judge(rows):
    """rows: dicts with count (None = no truth count), p, normal (None = not finished) and error."""
    el = [r for r in rows if r["count"] is not None and r["count"] >= 3]
    one = [r for r in rows if r["count"] == 1]
    per = lambda r: (r["normal"] or {}).get("period")
    ok = sum(near(per(r), r["p"]) for r in el)
    al = sum(near(per(r), r["p"] / 2) or near(per(r), r["p"] * 2) for r in el)
    fl = sum((r["normal"] or {}).get("quality") == "single_eclipse" and per(r) is None for r in one)
    gates = dict(accuracy=bool(el) and ok >= NEED * len(el) - 1e-9, aliases=bool(el) and al < ALIAS * len(el), singles=fl == len(one))
    unavailable = sum(r["count"] is None for r in rows)
    pending = sum(r["normal"] is None and r.get("error") is None for r in rows)
    verdict = "PARTIAL" if unavailable or pending else ("PASS" if all(gates.values()) else "FAIL")
    return dict(stars=len(rows), unavailable=unavailable, pending=pending, errors=sum(r.get("error") is not None for r in rows),
                eligible=len(el), correct=ok, aliases=al, singles=len(one), single_flags=fl, gates=gates, verdict=verdict)


def selftest():
    dt = 120 / 86400
    t = np.concatenate([np.arange(0, 10, dt), np.arange(12, 20, dt)])          # a 2-day hole
    assert cycles(t, dt, 4.0, 3.0) == {0, 1, 3, 4}, cycles(t, dt, 4.0, 3.0)    # centres 3, 7, (11 in the hole), 15, 19
    good = lambda p: dict(count=5, p=p, normal=dict(period=p * 1.0005, quality="ok"), error=None)
    bad = lambda p: dict(count=5, p=p, normal=dict(period=p / 2, quality="ok"), error=None)
    lost = dict(count=5, p=3.0, normal=None, error="ValueError: x")
    assert judge([good(3.0)] * 20)["verdict"] == "PASS"
    assert judge([good(3.0)] * 17 + [lost] * 3)["verdict"] == "PASS"           # exactly 85%, failed fits in the denominator
    assert judge([good(3.0)] * 16 + [lost] * 4)["verdict"] == "FAIL"           # a failed fit must count against it
    assert judge([good(3.0)] * 19 + [bad(3.0)])["verdict"] == "FAIL"           # 1 alias in 20 is exactly 5%, which is not under 5%
    assert judge([good(3.0)] * 20 + [dict(count=1, p=9.0, normal=dict(period=9.0, quality="ok"), error=None)])["verdict"] == "FAIL"
    assert judge([good(3.0)] * 20 + [dict(count=None, p=9.0, normal=None, error=None)])["verdict"] == "PARTIAL"
    # a no-light star can still have a finished result (no period): the band must stay PARTIAL because of the missing light alone
    assert judge([good(3.0)] * 20 + [dict(count=None, p=9.0, normal=dict(period=None, quality="no_light"), error=None)])["verdict"] == "PARTIAL"
    assert judge([good(3.0)] * 20 + [dict(count=2, p=9.0, normal=None, error=None)])["verdict"] == "PARTIAL"   # unfinished alone
    assert not near(3.0 * 1.0011, 3.0) and near(3.0 * 0.9991, 3.0)
    print("self-test: every case behaves as it must")


def main():
    from astropy.io import fits
    sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    rd = lambda p: json.loads(p.read_text(encoding="utf-8"))
    for need in ("acquisition.json", "truth_counts.json", "validation.json"):
        if not (OUT / need).exists():
            sys.exit(f"not ready: {need} does not exist yet")
    sample = rd(OLD / "sample.json")["selected"]
    man = {int(x["tic"]): x["files"] for x in rd(OUT / "acquisition.json")["manifest"]}
    truthp = OUT / "truth_counts.json"
    truth = {int(r["tic"]): r for r in rd(truthp)["records"]}
    th, res = sha(truthp), {}
    for f in sorted((OUT / "results").glob("*.json")):
        r = rd(f)
        if f.stat().st_mtime < truthp.stat().st_mtime:
            sys.exit(f"STOP: result {f.name} is older than the frozen truth file")
        if r["truth_sha256"] != th:
            sys.exit(f"STOP: result {f.name} names a different truth file")
        res[int(r["tic"])] = r
    print("stars", len(sample), "| with light", sum(bool(man[int(s['tic'])]) for s in sample), "| result files", len(res))
    differ, bands = [], {}
    for s in sample:
        tic, p, e = int(s["tic"]), float(s["p_bin_d"]), float(s["t0_btjd"])
        mine = None
        if man[tic]:
            got = set()
            for item in man[tic]:
                with fits.open(ROOT / item["path"], memmap=False) as h:
                    if int(h[0].header["TICID"]) != tic:
                        sys.exit(f"STOP: a file for another star: {item['path']}")
                    d = h[1].data
                    dt = float(h[1].header.get("TIMEDEL", h[0].header.get("TIMEDEL", 0)))
                    t = np.asarray(d["TIME"], float)
                    t = t[np.isfinite(t) & (np.asarray(d["QUALITY"]) == 0)]
                got |= cycles(t, dt, p, e)
            mine = len(got)
        if mine != truth[tic]["count"]:
            differ.append((tic, mine, truth[tic]["count"]))
        r = res.get(tic, {})
        bands.setdefault(int(s["band"]), []).append(dict(count=mine, p=p, normal=r.get("normal"), error=r.get("error")))
    print("truth counts that differ from Codex's frozen ones:", len(differ), differ[:10])
    theirs = {b["band"]: b for b in rd(OUT / "validation.json")["bands"]}
    same = not differ
    for b in sorted(bands):
        j = judge(bands[b])
        c = theirs[b]
        match = (j["eligible"], j["correct"], j["aliases"], j["singles"], j["single_flags"], j["verdict"]) == \
                (c["counts"]["eligible"], c["counts"]["correct"], c["counts"]["aliases"], c["counts"]["singles"], c["counts"]["single_flags"], c["verdict"]) \
            and {k: bool(v) for k, v in c["gates"].items()} == {k: bool(v) for k, v in j["gates"].items()}
        same &= match
        rate = f"{100 * j['correct'] / j['eligible']:.1f}%" if j["eligible"] else "no eligible stars"
        print(f"band {b}: {j} | correct {rate} | matches Codex: {match}")
    print("RECOUNT", "AGREES" if same else "DISAGREES: do not report a result before this is explained")


if __name__ == "__main__":
    selftest() if "--selftest" in sys.argv else main()
