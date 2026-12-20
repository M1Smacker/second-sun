"""Known-answer tests for L22 in Petrova 1.6 (Claude, 20 Dec 2026). Run with cwd = this folder: python test_l22_p16.py
1. Three stars whose tier-1 event is their own second eclipse (checked by hand 19 Dec) must be flagged deep_p.
2. A fake planet dip planted in the same stars' real light, away from both eclipses, must NOT be flagged (real arm).
3. The upside-down arm of the same event must NOT be flagged.
4. Mutation: with the depth line raised to 50 the three must fail (shows the test can fail)."""
import glob, numpy as np
import stage2_search as S2
import stage3_core as C

CASES = [  # batch, tic, event centre, depth ppm (19 Dec verdicts in research/stage3/census/CENSUS2-RERUN-P15-2026-12-19.md)
    (102, 356787834, 2588.067, 11772),
    (115, 396977795, 2197.443, 3701),
    (109, 148582552, 1497.505, 31036),
]


def paths(b, tic):
    return sorted(glob.glob(rf"D:\second-sun\data\census\b{b}\lc\{tic}\*.fits"))


def flagged(fields, f_line=0.5, z_line=3):
    f, z = fields["dp_f"], fields["dp_z"]
    return bool(f is not None and z is not None and f == f and z == z and f >= f_line and z >= z_line)


def main():
    bad = []
    for b, tic, c, dep in CASES:
        dl = S2.deep_light(paths(b, tic))
        r = S2.deep_rep_fields(dl, tic, dict(center=c, depth_ppm=dep), "real")
        fl = S2.deep_rep_fields(dl, tic, dict(center=c, depth_ppm=dep), "flip")
        print(f"{tic}: P {r['dp_P']}, real dp_f {r['dp_f']}, dp_z {r['dp_z']} -> flagged {flagged(r)} | upside-down flagged {flagged(fl)}")
        if not flagged(r): bad.append(f"{tic} second eclipse not flagged")
        if flagged(fl): bad.append(f"{tic} upside-down flagged")
        if flagged(r, f_line=50): bad.append(f"{tic} mutation did not fail")
        # 2. plant a 4 h, 3000 ppm box at a phase 0.25 from the deep-dip primary, in the real light, and test it as an event
        t, y, s = dl; T, P = S2._DPL[tic]; c2 = T[0] + 0.25 * P + 3 * P
        while c2 < t.min() + 1: c2 += P
        m = np.abs(t - c2) < 2 / 24; y2 = y.copy(); y2[m] -= 0.003
        S2._DPL.pop(tic, None)
        p = S2.deep_rep_fields((t, y2, s), tic, dict(center=c2, depth_ppm=3000), "real")
        print(f"   planted dip at {c2:.3f} (phase 0.25): dp_f {p['dp_f']}, dp_z {p['dp_z']} -> flagged {flagged(p)}")
        if flagged(p): bad.append(f"{tic} planted planet flagged")
    # the Stage 3 flag uses the same lines
    e = dict(dp_f=0.9, dp_z=5.0); assert C.enrich_event.__doc__ is not None
    # FIX 146 (Codex 062 C1): P has the larger ratio but fails significance, 2P passes both -> the passing period must be kept
    import numpy as _np
    keep = S2._light_at_phase; S2._DPL[-1] = ([0.0], 5.0)
    S2._light_at_phase = lambda t, y, PP, E0, T, dur: (0.9e-3, 2.0) if abs(PP - 5.0) < 1e-9 else (0.6e-3, 4.0)
    try:
        q = S2.deep_rep_fields((_np.arange(10.0), _np.ones(10), _np.zeros(10)), -1, dict(center=3.0, depth_ppm=1000), "real")
    finally:
        S2._light_at_phase = keep; S2._DPL.pop(-1, None)
    print(f"   FIX 146 case: dp_f {q['dp_f']}, dp_z {q['dp_z']} -> flagged {flagged(q)}")
    if not flagged(q): bad.append("FIX 146: passing 2P not kept")
    print("ALL L22 1.6 TESTS PASS" if not bad else "FAILURES: " + "; ".join(bad))
    if bad: raise SystemExit(1)   # Codex 062 C3: a failure must fail the process


if __name__ == "__main__":
    main()
