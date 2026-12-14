"""T187 same-chip context line for the vet sheet (evidence only, NEVER a veto; Donnie 012 showed a hard veto loses every plant in a flagged window).
Claude, 14 Dec 2026. For one event: peers = other stars of the same set with a best-product file in the same sector, camera and CCD (caller passes them, already fence-filtered).
For each peer: box of the event length at the event time vs the flanks within 1 d; z = (flank median - box mean) / (flank std / sqrt(n_box)).
Same way = dip (z >= 3) for a real event, bump (z <= -3) for an upside-down event. Abstains with fewer than 5 measurable peers."""
import numpy as np

MIN_PEERS, Z = 5, 3.0


def peer_z(t, f, center, dur_h):
    hw = dur_h / 48; ib = np.abs(t - center) < hw; ob = (np.abs(t - center) > 2 * hw) & (np.abs(t - center) < 1.0)
    if ib.sum() < 3 or ob.sum() < 20:
        return None, None
    base = np.median(f[ob]); s = np.std(f[ob])
    if not s > 0:
        return None, None
    return (base - f[ib].mean()) / (s / np.sqrt(ib.sum())), (base - f[ib].mean()) / base * 1e6


def line(peers, center, dur_h, sign=+1):
    """peers: list of (t, f) normalised arrays. sign +1 = real dip, -1 = upside-down event. Returns dict and a one-line text."""
    zs, ds = [], []
    for t, f in peers:
        z, d = peer_z(np.asarray(t), np.asarray(f), center, dur_h)
        if z is not None:
            zs.append(z); ds.append(d)
    n = len(zs)
    if n < MIN_PEERS:
        return dict(n=n, same=None, share=None, median_ppm=None), f"same-chip: ABSTAIN ({n} measurable peers, need {MIN_PEERS})"
    zs = np.array(zs) * sign; same = int((zs >= Z).sum()); med = float(np.median(np.array(ds) * sign))
    return dict(n=n, same=same, share=same / n, median_ppm=med), f"same-chip: {same} of {n} peers move the same way (>= {Z:g} sigma); median peer depth {med:.0f} ppm"
