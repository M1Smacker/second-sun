r"""T173: why did mono-cbp save dip events at made-up bumps in smoke.py? Made-up light only, a diagnosis with no pass rule.
For each kind of light: where the nearest event within the matching distance is (hours from the bump's middle; its edge is at 5 h), how strong it is, and whether it passes the
length and dependence cuts. 'chance' = the same test on the same noise WITHOUT a bump, at the same place. Also with sloped edges, as our planets have."""
import os, pathlib, shutil, sys
os.environ["NUMBA_NUM_THREADS"] = "1"; os.environ["MPLBACKEND"] = "Agg"
import numpy as np
sys.path.insert(0, "D:/second-sun/research/stage3/t173")
import compare as C

if __name__ == "__main__":
    tmp = pathlib.Path(C.ROOT) / "data" / f"t173-why-{os.getpid()}"
    tmp.mkdir()
    C.mono_init(str(tmp))
    try:
        for step in (30, 10):
            for shape in ("sharp", "sloped"):
                for depth in (0.01, 0.003):
                    near, kept, chance, dist, snr = 0, 0, 0, [], []
                    for s in range(20):
                        r = np.random.default_rng([1731, int(step * 100), s])
                        t = 2000 + np.arange(0, 26, step / 1440)
                        t = t[(t < 2012.4) | (t > 2013.4)]
                        c = 2000 + (6 if s % 2 else 19)
                        noise = r.normal(0, 1e-3 * (30 / step) ** .5, len(t))
                        x = np.abs(t - c)
                        b = (x < 5 / 24) * 1.0 if shape == "sharp" else np.clip((5 / 24 - x) / (0.1 * 10 / 24), 0, 1)
                        for f, isb in ((1 + noise + depth * b, 1), (1 + noise, 0)):
                            ev = [e for e in C.mono_events(t, f, C.err_rule(f))[0] if abs(e[0] - c) <= C.tol(10 / 24)]
                            if not isb:
                                chance += bool(ev)
                            elif ev:
                                near += 1
                                kept += any(C.cut_main(e) for e in ev)
                                e = max(ev, key=lambda e: e[2])
                                dist.append(round(abs(e[0] - c) * 24, 1)); snr.append(e[2])
                    print(f"{step} min, {shape} bump of {1e6 * depth:.0f} ppm: event near it {near} of 20 (passes the cuts {kept}); chance {chance}; hours from the middle {sorted(dist)}; strength {sorted(snr)}", flush=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
