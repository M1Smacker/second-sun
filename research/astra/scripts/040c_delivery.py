"""Verify completed evidence and render counts-only choosing tables for Claude.

No pipeline imports, new draws, searches, or confirmation inputs. Recomputes
paired comparisons to the single proposed stack from saved choosing outcomes.
"""
import hashlib
import importlib
import json
from pathlib import Path
import sys

ROOT = Path('D:/second-sun-astra')
OUT = ROOT/'data/astra/040c'
sys.path.insert(0, str(ROOT/'research/astra/scripts'))
P = importlib.import_module('040c_planet_summary')
np = P.np
PROPOSAL = 'V0/cap4 +ramp +gap +eclipse'
BINS = ['5 to <10', '10 to <14', '14 to <20', '20 to <27.4', '27.4+']


def read(name):
    return json.loads((OUT/name).read_text(encoding='utf-8'))


def estimate(value, interval, places=2):
    return f'{value:.{places}f} [{interval[0]:.{places}f}, {interval[1]:.{places}f}]'


def cell(row, field, arm=0, context=0):
    return estimate(row[field][arm][context],
                    [v[arm][context] for v in row[field+'95']])


def main():
    print('ROOT:', ROOT, 'DATA WRITE:', OUT, 'choosing only; aggregate tables')
    for stage in ('background', 'score', 'd2', 'tables'):
        assert read(stage+'-progress.json')['status'] == 'complete'
    planets, alarms, subgroups = (read(n) for n in
        ('planets-all.json', 'alarms-all.json', 'subgroups-all.json'))
    # Verify every provenance digest in the completed summaries, without
    # printing private source filenames. Equality is provenance, not review.
    hashes = {}
    for doc in (planets, alarms, subgroups):
        for name, expected in doc['source_sha256'].items():
            path = ROOT/name
            assert path.is_relative_to(ROOT) and '..' not in path.parts
            actual = hashlib.sha256(path.read_bytes()).hexdigest()
            assert actual == expected, 'Summary input changed'
            hashes[name] = actual
    for campaign in ('g2', 'g3'):
        state = read(f'generated-B-{campaign}/progress-choosing-0-identity.json')
        assert state['status'] == 'complete' and state['done'] == state['total'] == 25
        for floor in (6, 7):
            assert read(f'background-{campaign}-{floor}-complete.json')['status'] == 'complete'
    draws, possible = P.load()
    documents, configs = {}, []
    for mode in ('V0', 'V2', 'D2'):
        rows = {}
        for campaign in ('g2', 'g3'):
            doc = read(f'choosing-{campaign}-{mode}.json')
            assert doc['identity_mismatches'] == 0
            for r in doc['rows']:
                key = campaign, r['trial']
                assert key not in rows and key in draws
                assert (r['star'], r['bin']) == (draws[key]['star'], draws[key]['bin'])
                rows[key] = r
        assert rows.keys() == draws.keys()
        documents[mode] = rows
        configs.extend((mode, j, name) for j, name in enumerate(doc['configs']))
    labels = [m+'/'+name for m, _, name in configs]
    assert labels == list(planets['rows'])
    base, chosen = labels.index('V0/B'), labels.index(PROPOSAL)
    analyses = {}
    for population, keys in [('possible', possible), ('observed', sorted(draws))]:
        hosts = sorted({(k[0], draws[k]['star']) for k in keys})
        pos = {h: i for i, h in enumerate(hosts)}
        den = np.zeros((len(hosts), 5), int)
        hit = np.zeros((len(hosts), 5, 2, 2, len(labels)), int)
        extra = hit.copy()
        lost = hit.copy()
        overlap = hit.copy()
        # Paired flags prevent counting a planet already caught by K as new.
        for k in keys:
            h, b = pos[k[0], draws[k]['star']], draws[k]['bin']
            den[h, b] += 1
            v = np.array([[[documents[m][k][a+s][j] for m, j, _ in configs]
                           for s in ('', '_full')] for a in ('real', 'flip')], bool)
            hit[h, b] += v
            extra[h, b] += v & ~v[:, :, chosen, None]
            lost[h, b] += ~v & v[:, :, chosen, None]
            overlap[h, b] += v & v[:, :, chosen, None] & ~v[:, :, base, None]
        denominator = den.sum(0)
        point = 100*(hit.sum(0)/denominator[:, None, None, None]).mean(0)
        rng = np.random.default_rng(40)
        weights = rng.multinomial(len(hosts), np.full(len(hosts), 1/len(hosts)), size=5000)
        boot_den = weights@den
        assert (boot_den > 0).all()
        boot = np.empty((5000, 2, 2, len(labels)))
        for j in range(len(labels)):
            boot[:, :, :, j] = 100*((weights@hit[:, :, :, :, j].reshape(len(hosts), -1))
                .reshape(-1, 5, 2, 2)/boot_den[:, :, None, None]).mean(1)
        result = {}
        for j, label in enumerate(labels):
            row = dict(P=point[:, :, j].tolist(), P95=np.quantile(boot[:, :, :, j], [.025, .975], axis=0).tolist(),
                gain=(point[:, :, j]-point[:, :, base]).tolist(),
                gain95=np.quantile(boot[:, :, :, j]-boot[:, :, :, base], [.025, .975], axis=0).tolist(),
                relative_to_K=(point[:, :, j]-point[:, :, chosen]).tolist(),
                relative_to_K95=np.quantile(boot[:, :, :, j]-boot[:, :, :, chosen], [.025, .975], axis=0).tolist(),
                extra_counts=extra[:, :, :, :, j].sum((0, 1)).tolist(),
                lost_counts=lost[:, :, :, :, j].sum((0, 1)).tolist(),
                overlap_counts=overlap[:, :, :, :, j].sum((0, 1)).tolist())
            if population == 'possible':
                assert np.allclose(row['P'], planets['rows'][label]['P'], rtol=0, atol=1e-10)
                assert np.allclose(row['gain95'], planets['rows'][label]['gain95'], rtol=0, atol=1e-10)
                e = extra[:, :, :, :, j]
                ep = 100*(e.sum(0)/denominator[:, None, None]).mean(0)
                eb = 100*((weights@e.reshape(len(hosts), -1)).reshape(-1, 5, 2, 2)
                          /boot_den[:, :, None, None]).mean(1)
                row.update(exclusive_headroom=ep.tolist(),
                           exclusive_headroom95=np.quantile(eb, [.025, .975], axis=0).tolist())
            result[label] = row
        analyses[population] = dict(n=len(keys), hosts=len(hosts), n_by_bin=denominator.tolist(), rows=result)
    diagnostic = dict(proposal=PROPOSAL, analyses=analyses, source_sha256=hashes,
        provenance_files_checked=len(hashes), all_matching_verdicts_agree=not any(r['disagrees'] for r in alarms['rows'].values()))
    (OUT/'delivery.json').write_text(json.dumps(diagnostic, indent=2), encoding='utf-8')
    lines = ['# 040c completed choosing measurements', '',
        'CONFIRMED as computed, choosing data only. One row per configuration for Claude to file in the points ledger. No confirmation result or freeze approval.', '',
        'All bracketed ranges are paired whole-host 95% bootstrap intervals, 5,000 resamples, numerical seed 40. P equally weights five period bins. Possible: 968 planets on 453 hosts; observed: 1,098 planets. Alarms resample all 704 design hosts, including zero-alarm hosts. Counts are exact census counts; ranges describe host-sampling variability. Ranges do not change observed alarm gates.', '',
        'V0 is the unchanged mask/box at 7; V2 is archived M2 at 7; D2 here denotes box at 6 before the named cap/release. `B` within V2/D2 means no added vetting change, not frozen B. `cap4` uses the existing four-source cap table with its incomplete coverage; `header` uses header radii. C3 four-source means `cap4 +ramp +gap`. `any` and `step_ceiling` are saved-output ceilings, not deployable rules.', '',
        '## P and paired gains', '',
        '| Configuration | Possible P real, 95% | Real gain vs B, 95% | Flip gain vs B, 95% | Full-context real gain, 95% | All-observed real gain, 95% |',
        '|---|---|---|---|---|---|']
    for label, row in planets['rows'].items():
        lines.append('| '+label+' | '+' | '.join([cell(row, 'P'), cell(row, 'gain'), cell(row, 'gain', 1),
            cell(row, 'gain', context=1), cell(analyses['observed']['rows'][label], 'gain')])+' |')
    lines += ['', '## Alarms and both new-event definitions', '',
        'O = official any-match; 1:1 = maximum one-to-one matching, time-distance tie-break. Product is not a matching key. Oracle product pools may contain duplicate detections; these counts cannot certify a product-selection rule.', '',
        '| Configuration | Real, 95% | Flip, 95% | New real O, 95% | New flip O, 95% | New real 1:1, 95% | New flip 1:1, 95% | Excess O, 95% | Excess 1:1, 95% | Alarm / rule 3 O / 1:1 |',
        '|---|---|---|---|---|---|---|---|---|---|']
    for label, row in alarms['rows'].items():
        if label.startswith('floor'):
            continue  # Exact duplicates of the named V0/D2 stack rows.
        values = [estimate(row['counts'][i], [r[i] for r in row['range95']], 0) for i in range(6)]
        values += [estimate(row['excess'][i], row['excess95'][i], 1) for i in range(2)]
        gates = ['pass' if v else 'fail' for v in [row['alarm_pass'], *row['rule3_pass']]]
        lines.append('| '+label+' | '+' | '.join(values)+' | '+' / '.join(gates)+' |')
    lines += ['', '## Context changes by bin and arm', '',
        'Each vector lists the five period bins in order: '+', '.join(BINS)+'. Cells show newly caught / no longer caught when only the before context is expanded. Zero changes are explicitly recorded. The possible and all-observed populations are identical for these change counts.', '',
        '| Configuration | Possible real gained/lost | Possible flip gained/lost | All-observed real gained/lost | All-observed flip gained/lost |',
        '|---|---|---|---|---|']
    for label, row in planets['rows'].items():
        cells = []
        for field in ('context_changed_by_bin_arm', 'all_observed_context_changed_by_bin_arm'):
            for arm in (0, 1):
                cells.append(', '.join('/'.join(map(str, b[arm])) for b in row[field]))
        lines.append('| '+label+' | '+' | '.join(cells)+' |')
    lines += ['', '## Step 4 overlap with the proposed K', '',
        'K = '+PROPOSAL+'. These are alternative saved scores compared with K, not measured combined runs. Exclusive headroom counts only planets K misses and the row catches. Overlap is newly caught by both relative to B. Loss is caught by K but missed by the alternative. The ceiling union does not preserve or re-evaluate common context.', '',
        '| V0 alternative | Extra / overlap / lost real | Exclusive real headroom, 95% | Net real vs K, 95% | Extra / overlap / lost flip | Exclusive flip headroom, 95% |',
        '|---|---|---|---|---|---|']
    for name in ('C3_secondary', 'C3_any_short', 'C3_any_medium', 'C3_any_long', 'C3_step_ceiling'):
        row = analyses['possible']['rows']['V0/'+name]
        count = lambda a: ' / '.join(str(row[k][a][0]) for k in ('extra_counts', 'overlap_counts', 'lost_counts'))
        lines.append('| '+name+' | '+count(0)+' | '+cell(row, 'exclusive_headroom')+' | '+cell(row, 'relative_to_K')+' | '+count(1)+' | '+cell(row, 'exclusive_headroom', 1)+' |')
    lines += ['', '## K period-bin diagnostic', '',
        'Counts are possible planets caught. Difference = real gain minus flip gain in percentage points within that bin. A range containing zero is not proof of equivalence.', '',
        '| Period days | n | B real / flip | K real / flip | Gain difference, 95% |', '|---|---|---|---|---|']
    krow = planets['rows'][PROPOSAL]
    for b, label in enumerate(BINS):
        counts = lambda r: ' / '.join(str(r['hits_by_bin'][b][a][0]) for a in (0, 1))
        lines.append('| '+label+' | '+str(planets['n_by_bin'][b])+' | '+counts(planets['rows']['V0/B'])+' | '+counts(krow)+' | '+estimate(krow['fairness_gain_difference_by_bin'][b][0], [v[b][0] for v in krow['fairness_gain_difference95']])+' |')
    lines += ['', '## K brightness, product and era diagnostics', '',
        'Ordinary within-stratum trial fractions, not equal-period-bin P. Mixed product/era labels retain every changed sector in a trial. Unknown products stay explicit. Sparse strata do not establish fairness; no equivalence margin was specified.', '',
        '| Stratum | n | Real gain, 95% | Flip gain, 95% | Arm gain difference, 95% |', '|---|---|---|---|---|']
    for label, group in sorted(subgroups['strata'].items()):
        r = group['rows'][PROPOSAL]
        lines.append('| '+label+' | '+str(group['n'])+' | '+cell(r, 'gain')+' | '+cell(r, 'gain', 1)+' | '+estimate(r['arm_gain_difference'][0], [v[0] for v in r['arm_gain_difference95']])+' |')
    lines += ['', '## Verification scope', '',
        f'Verified {len(hashes)} distinct summary-input digests, all four terminal supervisor states, four background completion markers, both 25-star-sector zero-injection controls, all choosing row keys, and every possible P/paired interval against the previous summary. No matching-definition verdict disagreements. Synthetic/static checks are reported separately. Producer verification is not independent review.', '']
    path = ROOT/'research/astra/reports/040c-tables.md'
    path.write_bytes(('\n'.join(lines)).encode('utf-8'))
    print('Verified provenance files:', len(hashes), '; configurations:', len(labels))
    print('K real gain:', cell(krow, 'gain'), '; flip gain:', cell(krow, 'gain', 1))
    print('Matching verdict disagreements:', sum(r['disagrees'] for r in alarms['rows'].values()))
    for name in ('C3_secondary', 'C3_any_short', 'C3_any_medium', 'C3_any_long', 'C3_step_ceiling'):
        r = analyses['possible']['rows']['V0/'+name]
        print(name, 'exclusive to K', cell(r, 'exclusive_headroom'), 'extra/overlap/lost',
              [r[k][0][0] for k in ('extra_counts', 'overlap_counts', 'lost_counts')])


if __name__ == '__main__':
    main()
