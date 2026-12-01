r"""T173 made-up check (Claude, 1 Dec 2026): does unmodified mono-cbp run properly here? Made-up light only, offline. Committed before mono-cbp is installed.
It opens no real light, and no score of Petrova or mono-cbp on real light is made here. Default settings, nothing tuned. A dip counts as found if mono-cbp saves an
event within 0.3 days of the dip's middle. Two counts: 'all' = every saved event; 'kept' = after its suggested cuts (SNR 5 or more, 1 day or
shorter, det_dependence 0). Its many-star check is not used here.
LIGHT: 26 days in 30-minute steps with a 1-day gap, normalised to 1, random noise 1,000 ppm, flux errors 1,000 ppm, 40 seeds for each case. The eclipses are already cut
(10 gaps of 0.3 days, one every 2.6 days), so mono-cbp gets no catalogue and no mask. Dips and bumps are placed at least 0.6 days from every gap and edge.
PASS RULES (all must hold, otherwise T173 stops until the cause is found):
 1 a clear dip (1%, 10 hours) is found ('all') in at least 38 of 40;
 2 the same bump, upside-down, gives a dip event ('all') at its place in at most 4 of 40;
 3 pure noise has at most 1.0 'kept' event per 26 days on average, and noise turned upside-down at most 1.0 as well;
 4 the same light run twice gives exactly the same events;
 5 with an eclipse of 30% left uncut, an event is found there in at least 30 of 40 (shows why we cut eclipses first); with it cut, in at most 4 of 40;
 6 2-minute light of the same stars (noise 1,000 x sqrt(15) ppm per point) also finds the clear dip in at least 38 of 40, and no saved event time is NaN.
REPORTED, NO RULE: 3,000 ppm dips of 6, 10, 15 and 20 hours, on quiet light and on light with a wave (2,000 ppm, 3.1 days); 'kept' events on that wave without dips, both ways.
Network calls stop the run. No mono-cbp model file is loaded, and nothing is written outside a new temp folder under data\.
Run (only with mono-cbp's own environment): data\mono-cbp-venv\Scripts\python.exe -I -B research\stage3\t173\made_up_check.py"""
import logging, os, shutil, socket, sys, tempfile, warnings

ROOT = "D:/second-sun"
TMP = tempfile.mkdtemp(prefix="mono-cbp-check-", dir=f"{ROOT}/data")
for k in ("TMP", "TEMP", "HOME", "USERPROFILE", "XDG_CACHE_HOME", "XDG_CONFIG_HOME", "MPLCONFIGDIR", "ASTROPY_CACHE_DIR", "LIGHTKURVE_CACHE_DIR"):
    os.environ[k] = TMP
os.environ["MPLBACKEND"] = "Agg"
os.environ["NUMBA_NUM_THREADS"] = "2"


def blocked(*a, **k):
    raise OSError("network blocked by the made-up check")


socket.socket.connect = socket.socket.connect_ex = blocked
socket.create_connection = socket.getaddrinfo = blocked
warnings.filterwarnings("ignore")
sys.path.insert(0, f"{ROOT}/data/mono-cbp-pkg-2026-12-01")      # the unchanged code at commit 8d373b48 (not the PyPI copy)
import numpy as np
from mono_cbp import TransitFinder
from mono_cbp.config import get_default_config

logging.disable(logging.CRITICAL)
CUTS = [1.3 + 2.6 * i for i in range(10)]
GAP = (12.4, 13.4)
SD = 1e-3


def grid(step_min=30):
    t = np.arange(0, 26, step_min / 1440)
    return t[(t < GAP[0]) | (t > GAP[1])] + 2000.0


def uncut(t, keep_first=False):
    k = np.ones(len(t), bool)
    for c in CUTS[1 if keep_first else 0:]:
        k &= np.abs(t - 2000 - c) > 0.15
    return k


def place(r, hours):
    """a random middle, at least 0.6 days plus half a dip from every gap and edge (fewer days if that cannot fit)"""
    edges = np.array([0, 26, *GAP, *[c - .15 for c in CUTS], *[c + .15 for c in CUTS]])
    c = np.arange(0.5, 25.5, 0.01)
    for margin in (0.6, 0.5, 0.4, 0.3, 0.2):
        ok = c[(np.abs(c[:, None] - edges).min(1) > margin + hours / 48) & ((c < GAP[0]) | (c > GAP[1]))]
        if len(ok):
            return float(r.choice(ok)) + 2000.0, margin
    raise RuntimeError("no place for the dip")


def box(t, c, hours, depth):
    return -depth * np.clip((hours / 48 - np.abs(t - c)) / (0.1 * hours / 24), 0, 1)


COUNT = [0]


def find(t, f, err):
    """the saved events of one light curve, run through mono-cbp's own process_file (no catalogue, no mask)"""
    COUNT[0] += 1                                          # a new file each time: Windows can keep the last one open
    p = os.path.join(TMP, f"TIC_{COUNT[0]}_01.npz")
    np.savez(p, time=t, flux=f, flux_err=np.full(len(t), err))
    cfg = get_default_config()
    cfg["transit_finding"]["generate_event_snippets"] = False
    cfg["transit_finding"]["save_event_snippets"] = False
    tf = TransitFinder(catalogue=None, sector_times=None, config=cfg)
    tf.process_file(p)
    R = tf.results
    return [(float(a), float(b), float(c), int(d)) for a, b, c, d in zip(R["event_times"], R["event_durations"], R["event_snrs"], R["det_dependence"])]


def kept(ev):
    return [e for e in ev if e[2] >= 5 and e[1] <= 1 and e[3] == 0]


def hit(ev, c):
    return any(abs(e[0] - c) <= 0.3 for e in ev)


def main():
    print("mono-cbp runs from:", sys.modules["mono_cbp"].__file__)
    t0 = grid()
    t = t0[uncut(t0)]
    N, n = 40, dict(dip=0, dipk=0, bump=0, noise=0, flip=0, same=0, ecl=0, cut=0, fast=0, nan=0)
    margins = set()
    for s in range(N):
        r = np.random.default_rng([173, s])
        noise0 = r.normal(0, SD, len(t0))
        noise = noise0[uncut(t0)]
        c, mg = place(r, 10)
        margins.add(mg)
        e = find(t, 1 + noise + box(t, c, 10, 0.01), SD)
        n["dip"] += hit(e, c)
        n["dipk"] += hit(kept(e), c)
        n["same"] += e == find(t, 1 + noise + box(t, c, 10, 0.01), SD)
        n["bump"] += hit(find(t, 1 + noise - box(t, c, 10, 0.01), SD), c)
        n["noise"] += len(kept(find(t, 1 + noise, SD)))
        n["flip"] += len(kept(find(t, 1 - noise, SD)))
        ecl = box(t0, 2000 + CUTS[0], 6, 0.3)
        k = uncut(t0, keep_first=True)
        n["ecl"] += hit(find(t0[k], (1 + noise0 + ecl)[k], SD), 2000 + CUTS[0])
        n["cut"] += hit(find(t, (1 + noise0 + ecl)[uncut(t0)], SD), 2000 + CUTS[0])
        tf = grid(2)
        tf = tf[uncut(tf)]
        sf = SD * np.sqrt(15)
        e = find(tf, 1 + r.normal(0, sf, len(tf)) + box(tf, c, 10, 0.01), sf)
        n["fast"] += hit(e, c)
        n["nan"] += sum(not np.isfinite(x[0]) for x in e)
        if s % 10 == 9:
            print("seed", s + 1, "of", N, flush=True)
    rules = [("1 clear dip found", n["dip"] >= 38, f"{n['dip']} of {N} (kept: {n['dipk']})"), ("2 a bump gives no dip event", n["bump"] <= 4, f"{n['bump']} of {N}"),
             ("3 pure noise, kept events per light curve", n["noise"] / N <= 1 and n["flip"] / N <= 1, f"{n['noise'] / N:.2f}, upside-down {n['flip'] / N:.2f}"),
             ("4 the same light gives the same events", n["same"] == N, f"{n['same']} of {N}"),
             ("5 eclipse left in, then cut", n["ecl"] >= 30 and n["cut"] <= 4, f"{n['ecl']} and {n['cut']} of {N}"),
             ("6 2-minute light", n["fast"] >= 38 and n["nan"] == 0, f"{n['fast']} of {N}; NaN times {n['nan']}")]
    for name, ok, v in rules:
        print("pass" if ok else "FAIL", "|", name, "|", v)
    print("smallest distance used between the dip's edge and a gap (days):", min(margins))
    print("REPORTED, NO RULE: 3,000 ppm dips found (all / kept, of 40)")
    for lab, amp in (("quiet", 0), ("wave of 2,000 ppm, 3.1 days", 2e-3)):
        for h in (6, 10, 15, 20):
            a = b = 0
            for s in range(N):
                r = np.random.default_rng([1730 + h, s])
                w = amp * np.sin(2 * np.pi * t / 3.1 + r.uniform(0, 2 * np.pi))
                c, mg = place(r, h)
                e = find(t, 1 + w + r.normal(0, SD, len(t)) + box(t, c, h, 0.003), SD)
                a, b = a + hit(e, c), b + hit(kept(e), c)
            print(f"  {lab}, {h} h: {a} / {b}  (distance to a gap at least {mg} days)", flush=True)
    up = dn = 0
    for s in range(N):
        r = np.random.default_rng([1790, s])
        x = 2e-3 * np.sin(2 * np.pi * t / 3.1 + r.uniform(0, 2 * np.pi)) + r.normal(0, SD, len(t))
        dn, up = dn + len(kept(find(t, 1 + x, SD))), up + len(kept(find(t, 1 - x, SD)))
    print(f"  wave without dips: kept events per light curve {dn / N:.2f}, upside-down {up / N:.2f}")
    print("VERDICT:", "PASS" if all(x[1] for x in rules) else "FAIL: T173 stops until the cause is found")


if __name__ == "__main__":
    try:
        main()
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
