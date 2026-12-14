import sys, pathlib, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import same_chip as S
rng = np.random.default_rng(1); t = np.arange(0, 4, 2 / 1440)
def star(dip=0.0, c=2.0, d=3.0):
    f = 1 + rng.normal(0, 3e-4, t.size); f[np.abs(t - c) < d / 48] -= dip; return t, f
def test_abstain():
    assert S.line([star() for _ in range(4)], 2.0, 3.0)[0]["same"] is None
def test_shared_dimming_seen():
    r, txt = S.line([star(1e-3) for _ in range(8)] + [star() for _ in range(2)], 2.0, 3.0)
    assert r["same"] == 8 and r["n"] == 10, txt
def test_quiet_chip():
    r, _ = S.line([star() for _ in range(10)], 2.0, 3.0); assert r["same"] <= 1
def test_arm_symmetric():
    up = [(t, 2 - f) for t, f in [star(1e-3) for _ in range(8)]]
    assert S.line(up, 2.0, 3.0, sign=-1)[0]["same"] == 8
if __name__ == "__main__":
    for k, v in list(globals().items()):
        if k.startswith("test_"): v(); print("PASS", k)
