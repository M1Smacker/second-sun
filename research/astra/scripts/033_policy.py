"""D2's preregistered cap, ladder and paired eligibility checks. No pipeline imports."""
import math

LADDER = (7., 6.75, 6.5, 6.25, 6.)
RADIUS_2RJ = 2 * 69911 / 695700


def depth_cap(radii):
    usable = [float(r) for r in radii if r is not None and math.isfinite(float(r)) and float(r) > 0]
    return 1e6 * min(1., (RADIUS_2RJ / min(usable)) ** 2) if usable else None


def choose(table):
    assert [r['threshold'] for r in table] == list(LADDER)
    eligible = [r['threshold'] for r in table if r['real'] <= 174 and r['flip'] <= 79]
    return min(eligible) if eligible else LADDER[0]


def paired_summary(records, scores):
    """Validate saved eligible records, then summarize both arms on the same rows.

    The caller excludes empty selected products before writing records. No fixed
    denominator is inferred from the requested number of draws.
    """
    expected = {(r['campaign'], r['trial']): r for r in records}
    assert len(expected) == len(records), 'Duplicate eligible records'
    result = {}
    for version, rows in scores.items():
        actual = {(r['campaign'], r['trial']): r for r in rows}
        assert len(actual) == len(rows) and actual.keys() == expected.keys(), 'Paired eligibility mismatch'
        for key, row in actual.items():
            assert row['bin'] == expected[key]['bin'] and row['star'] == expected[key]['star']
        result[version] = {'n': len(rows), 'by_bin': [sum(r['bin'] == b for r in rows) for b in range(5)],
                           'real': sum(bool(r['real'][0]) for r in rows),
                           'flip': sum(bool(r['flip'][0]) for r in rows)}
    return result
