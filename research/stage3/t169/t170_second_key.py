"""T170, second key (Claude, 30 Nov 2026): is T169's 1.6% excess mostly the daily training mean? Pure arithmetic, made-up times only.

It uses T169's rules (days from the first frame, a 1 d training guard, a reference 0.5 to 2 d outside the dip) but none of Codex 039's code,
no pixels and no fit. With no predictors, an output frame is its own value minus the mean of its day's training frames. If the claim were
wrong, the old contrast would not give about 101.43%, or the protected one would not give 100%."""
import numpy as np

t = np.arange(0, 25, 1 / 48) + 1500.0
t = t[(t < 1511.5) | (t > 1513)]
day = np.floor(t - t.min()).astype(int)


def run(c, h, guard=1.0, protect=False):
    """Returns (kept share, inside frames, reference frames), or None if the old minimums (5 and 20 frames) are not met."""
    dip = (np.abs(t - c) <= h / 48).astype(float)          # a box of depth 1: the share is the same for any depth and either sign
    out, sees_dip = np.empty(len(t)), np.zeros(len(t), bool)
    for d in np.unique(day):
        te = day == d
        a, b = t[te].min(), t[te].max()
        train = (t < a - guard) | (t > b + guard)
        out[te] = dip[te] - dip[train].mean()
        sees_dip[te] = dip[train].any()
    far = np.abs(t - c) - h / 48
    inside, near = far <= 0, (far > 0.5) & (far <= 2.0)
    if protect:
        near &= ~sees_dip
    if inside.sum() < 5 or near.sum() < 20:
        return None
    contrast = lambda x: x[inside].mean() - x[near].mean()
    return contrast(out) / contrast(dip), int(inside.sum()), int(near.sum())


old, new, wide = run(1518.0, 13), run(1518.0, 13, protect=True), run(1518.0, 13, guard=4.0)
print(f"T169's geometry (13 h, centre 1518.0): old reference {100 * old[0]:.6f}% with {old[2]} reference frames;"
      f" protected {100 * new[0]:.6f}% with {new[2]}; a 4 d guard (no contamination) {100 * wide[0]:.6f}%")
print("Codex 039 reports 101.430569685% (144 frames) and 100% (21 frames)")
ok = abs(100 * old[0] - 101.430569685) < 1e-6 and abs(new[0] - 1) < 1e-12 and old[2] == 144 and new[2] == 21 and abs(wide[0] - 1) < 1e-12
for h in (5, 8, 13, 20):
    got = [run(1518.0 + p, h, protect=True) for p in (0.0, 0.25, 0.5, 0.75)]
    print(f"{h} h, protected, four phases:", ["too few frames" if g is None else f"{100 * g[0]:.4f}% ({g[2]})" for g in got])
print("SECOND KEY AGREES" if ok else "SECOND KEY DOES NOT AGREE")
