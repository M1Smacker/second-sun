r"""T174: how often does each 95% interval include the true difference, for 40 planets against 40 fakes? Exact: every possible pair of results is used, weighted by its chance. No real data.
It compares the first rule (a bootstrap, replaced here by its exact distribution) with score.py's new Wilson/Newcombe interval."""
import sys
import numpy as np
from scipy.stats import binom

sys.path.insert(0, "D:/second-sun/research/stage3/t174")
import score as S

N, k = 40, np.arange(41)
new = np.array([[S.interval(np.arange(N) < i, np.arange(N) < j) for j in k] for i in k])
diffs = np.arange(-N, N + 1) * 100 / N
pm = [binom.pmf(k, N, i / N) for i in k]
old = np.empty_like(new)
for i in k:
    for j in k:
        c = np.cumsum(np.convolve(pm[i], pm[j][::-1]))
        old[i, j] = diffs[np.searchsorted(c, .025 - 1e-12)], diffs[min(np.searchsorted(c, .975 - 1e-12), 2 * N)]
grid = np.round(np.arange(.02, .99, .02), 2)
out = {"bootstrap (old)": [], "Wilson/Newcombe (new)": []}
for p in grid:
    for q in grid:
        w, d = np.outer(binom.pmf(k, N, p), binom.pmf(k, N, q)), 100 * (p - q)
        for name, x in (("bootstrap (old)", old), ("Wilson/Newcombe (new)", new)):
            out[name].append((float((w * ((x[..., 0] <= d + 1e-9) & (d - 1e-9 <= x[..., 1]))).sum()), p, q))
for name, v in out.items():
    c = np.array([x[0] for x in v])
    print(f"{name}: includes the truth {100 * c.mean():.1f}% of the time on average, lowest {100 * c.min():.1f}% (true shares {min(v)[1]:.2f} and {min(v)[2]:.2f}); "
          f"under 93% at {100 * np.mean(c < .93):.0f}% of the {len(v)} pairs of true shares")
for a, b in ((40, 0), (0, 0), (40, 40), (28, 12), (24, 8)):
    print(f"  {a} of 40 against {b} of 40: old {old[a, b][0]:+.1f} to {old[a, b][1]:+.1f}; new {new[a, b][0]:+.1f} to {new[a, b][1]:+.1f}")
for name, x in (("old", old), ("new", new)):
    v = np.array([[S.verdict(100 * (i - j) / N, *x[i, j]) for j in k] for i in k])
    print(f"  {name} rule: the smallest number of planets kept that passes, with 0, 4, 8, 12 and 16 fakes passed:", [int(min(i for i in k if v[i, j] == "EYES CAN TELL THEM APART")) for j in (0, 4, 8, 12, 16)])
