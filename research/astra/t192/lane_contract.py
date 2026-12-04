"""Pre-integration short-lane merge contract. No pipeline or photometry imports.

The caller must supply an authorized prepared-product scorer and full-tier
integration. This module alone is NOT a Stage 3 adapter or a scientific test.
"""
import math

SHORT_H = (0.75, 1.0, 1.5, 2.0, 2.5)


def effective_width(requested_h, bin_d):
    if not (math.isfinite(requested_h) and requested_h > 0
            and math.isfinite(bin_d) and bin_d > 0):
        raise ValueError('Positive finite width and bin spacing required')
    count = max(int(round(requested_h * 60 / (bin_d * 1440))), 1)
    return count, count * bin_d * 24


def overlaps(a, b):
    return abs(a['center'] - b['center']) <= (
        0.1 + max(a['dur_h'], b['dur_h']) / 48)


def merge_additive(stock, short):
    """Preserve stock records exactly; merge short events against stock first.

    Inputs are for ONE star/sector/product/arm. Widths must already be effective.
    Caller-owned dictionaries are never changed by this function.
    """
    for event in list(stock) + list(short):
        if not all(math.isfinite(event[k]) for k in ('center', 'dur_h', 'snr')):
            raise ValueError('Nonfinite event')
        if event['dur_h'] <= 0:
            raise ValueError('Nonpositive effective width')
    added = []
    for event in sorted(short, key=lambda e: (e['snr'], e['center'], e['dur_h']), reverse=True):
        if not any(overlaps(event, old) for old in list(stock) + added):
            added.append(dict(event))
    return list(stock) + added


def shadow_queue(stock_fn, short_fn, bin_d, *, enabled=False):
    """Contract facade, not integrated into Stage 3. Call stock exactly once.

    short_fn receives a tuple of deduplicated effective widths. It must return
    candidates at fixed threshold 7 using the unmodified prepared product.
    Full-tier vetting is deliberately not replaced with a permissive stub.
    """
    stock = stock_fn()
    if not enabled:
        return stock
    widths = tuple(dict.fromkeys(effective_width(d, bin_d)[1] for d in SHORT_H))
    candidates = short_fn(widths)
    if any(not any(math.isclose(e['dur_h'], d, rel_tol=0, abs_tol=1e-12)
                   for d in widths) for e in candidates):
        raise ValueError('Short events must carry effective widths')
    return merge_additive(stock, [e for e in candidates if e['snr'] >= 7])
