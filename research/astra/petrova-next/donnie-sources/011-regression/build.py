from pathlib import Path
import datetime as dt, difflib, hashlib, re

H = Path(__file__).resolve().parent
R = Path(r"D:\second-sun\pipeline")
NAMES = ("petrova_mask.py", "detect_v2.py", "stage2_search.py")
for name in NAMES:
    src = R / name
    assert src.is_file() and not src.is_symlink() and src.resolve().parent == R, src
base = {n: (R/n).read_bytes() for n in NAMES}

def stamp(msg):
    print(dt.datetime.now(dt.timezone.utc).isoformat(), msg, flush=True)

def text(b):
    return b.decode("utf-8").replace("\r\n","\n").replace("\r","\n")

def rep(a,x,y):
    assert a.count(x)==1, x
    return a.replace(x,y,1)

def patch_pm(src, tags):
    if 1 in tags:
        src = rep(src, '; cyc = [np.floor((tc - T0 - off) / P + 0.5) for _, tc, _, _ in runs]', '')
        src = rep(src, '            if j != i and s2 == sign and cyc[j] != cyc[i] and ', '            delta = abs(tc2 - tc)\n            n_orbits = int(np.rint(delta / P))\n            if j != i and s2 == sign and n_orbits >= 1 and ')
        src = rep(src, '                d = min(abs(ph[i] - ph[j]), 1 - abs(ph[i] - ph[j])) * P', '                d = abs(delta - n_orbits * P)')
    if 2 in tags:
        helper = '''def merged_circular_intervals(old, center, half):
    """Circular union on [0,1]; preserve inputs. half is in cycles."""
    if half >= 0.5:
        return [(0.0, 1.0)]
    center %= 1.0
    lo, hi = center - half, center + half
    spans = ([(0.0, hi), (lo + 1.0, 1.0)] if lo < 0 else
             [(lo, 1.0), (0.0, hi - 1.0)] if hi > 1 else [(lo, hi)])
    out = []
    for a, b in sorted([*old, *spans]):
        if out and a <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out


'''
        src = rep(src, 'def complement(t, f, keep, c, P):', helper + 'def complement(t, f, keep, c, P):')
        src = rep(src, '''    out = np.zeros(len(t), bool); used = 0.0
    for zp, p0, half in sorted(rec, reverse=True):
        if used + 2 * half / P > CAP:
            continue
        used += 2 * half / P''','''    out = np.zeros(len(t), bool); occupied = []
    for zp, p0, half in sorted(rec, reverse=True):
        proposal = merged_circular_intervals(occupied, p0, half / P)
        if sum(r - l for l, r in proposal) > CAP + 1e-12:
            continue
        occupied = proposal''')
    if 3 in tags:
        src = rep(src,'def veto_events(ev):','def veto_events(ev, *, replayable_sectors=None):')
        src = rep(src,'    real events, upside-down against upside-down (one code, both arms). Binaries of P under 13 d are never vetoed."""','''    real events, upside-down against upside-down (one code, both arms). Binaries of P under 13 d are never vetoed.
    Omit replayable_sectors for legacy semantics only. New callers must provide an arm-independent callback
    (tic, sector, phase, dur_h) -> independently searchable sector IDs; None means unassessable and raises.
    Explicitly distinguish no eligible sectors (empty set) from missing search coverage (None)."""''')
        src = rep(src,'            nmin = VETO_NMIN if len(set(sec[oth])) >= 3 else 1          # a star with 3 or more other sectors: a real eclipse returns in at least NMIN of them','''            if replayable_sectors is None:
                other = set(sec[oth])
            else:
                eligible = replayable_sectors(int(g.tic.iloc[0]), int(sec[i]), float(ph[i]), float(d[i]))
                if eligible is None:
                    raise ValueError("missing replayable phase coverage")
                other = set(eligible) - {int(sec[i])}
            nmin = VETO_NMIN if len(other) >= 3 else 1''')
        src = rep(src,'                    hits.add(int(sec[j]))','                    if int(sec[j]) in other:\n                        hits.add(int(sec[j]))')
    return src

def transform(n, src, tags):
    if n == "petrova_mask.py":
        return patch_pm(src, tags)
    if n == 'detect_v2.py':
        if 4 in tags:
            src = rep(src, '    return centre, (med - m) / sig, m','    if not np.isfinite(sig) or sig <= 0:\n        return centre, np.full_like(m, np.nan), m\n    return centre, (med - m) / sig, m')
        if 5 in tags:
            src=rep(src,'np.where(np.nan_to_num(snr) >= thr)[0]', 'np.flatnonzero(np.isfinite(snr) & (snr >= thr))')
    if n == 'stage2_search.py' and 6 in tags:
        src=rep(src,'np.where(np.nan_to_num(snr) >= thr)[0]', 'np.flatnonzero(np.isfinite(snr) & (snr >= thr))')
    return src

def put(p,b):
    assert p.is_relative_to(H) and not p.is_symlink(), p
    if p.exists():
        assert p.read_bytes() == b, f"already exists with other content: {p}"
    else:
        p.write_bytes(b)

def render(n,b,tags):
    src = text(b)
    dst = transform(n,src,tags)
    if src==dst: return b
    return dst.replace("\n", "\r\n" if b.count(b"\r\n") == b.count(b"\n") else "\n").encode("utf-8")

variants = {"baseline":set(), "mask-cycle":{1}, "mask-cap":{2}, "mask-cycle-cap":{1,2}, "patched":set(range(1,7))}
variants.update({f"mutant-{i}":set(range(1,7))-{i} for i in range(1,7)})
for variant,tags in variants.items():
    p=H/variant
    p.mkdir(exist_ok=True)
    assert p.resolve().parent==H and not p.is_symlink(),p
    for name, b in base.items():
        result=render(name,b,tags)
        put(p/name,result)
        if variant in ("baseline","patched"):
            stamp(f"{variant} {name} bytes={len(result)} sha256={hashlib.sha256(result).hexdigest()}")

def output_patch(label,tags):
    lines=[]
    for n,b in base.items():
        s,t=text(b), text(render(n,b,tags))
        if s==t: continue
        lines.extend(difflib.unified_diff(s.splitlines(keepends=True),t.splitlines(keepends=True), fromfile=f"a/pipeline/{n}", tofile=f"b/pipeline/{n}"))
    put(H/(label+'.patch'),''.join(lines).encode("utf-8"))
for a, tags in (('bug1-cycle',{1}),('bug2-cap',{2}),('bug3-veto-api',{3}),('bug4-finite',{4,5,6}),('all-proposed',set(range(1,7)))):
    output_patch(a,tags)
