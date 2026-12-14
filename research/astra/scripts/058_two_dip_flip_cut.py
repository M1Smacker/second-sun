from __future__ import annotations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / 'data' / 'astra' / '056' / 'e'
OUT = ROOT / 'data' / 'astra' / '058'
CUT = 13.336121678253685

assert SRC.resolve() == (ROOT / 'data').resolve() / 'astra' / '056' / 'e'
assert OUT.resolve() == (ROOT / 'data').resolve() / 'astra' / '058'
assert (SRC / 'progress.json').is_file()
assert json.loads((SRC / 'progress.json').read_text(encoding='utf-8'))['state'] == 'unqualified'
cal = json.loads((SRC / 'calibration.json').read_text(encoding='utf-8'))
assert cal['flipped']['budget'] == 32 and cal['flipped']['controls'] == 378
assert abs(cal['flipped']['stock_cut'] - CUT) < 1e-12

# Stock alarms are the vetted stock alerts selected by the strict > cut rule.
control_files = sorted((SRC / 'runs' / 'DEV').glob('*/control/result.json'))
assert len(control_files) == 378
native_alarm_count = 0
native_stock_candidates = 0
for p in control_files:
    result = json.loads(p.read_text(encoding='utf-8'))
    for alert in result['native']:
        if alert['lane'] == 'stock' and alert['vetted']:
            native_stock_candidates += 1
            native_alarm_count += alert['score'] > CUT

# Re-score each fixed easy trial with the same strict shared cut. A trial passes
# only if a vetted stock alert above the cut matches its injected event and has
# the bench's pre-existing minimum matching score of 12.
easy_dirs = sorted((SRC / 'runs' / 'DEV').glob('*/easy_*'))
assert len(easy_dirs) == 12
trials = []
for folder in easy_dirs:
    result = json.loads((folder / 'result.json').read_text(encoding='utf-8'))
    sign = 'native' if folder.name == 'easy_native' else 'flipped'
    assert sign in ('native', 'flipped')
    truth = result['truth']
    assert len(truth) == 1
    planted = truth[0]
    matched_scores = []
    for alert in result[sign]:
        if alert['lane'] != 'stock' or not alert['vetted'] or not (alert['score'] > CUT):
            continue
        for ev in alert['evidence']:
            if (ev['visit'] == str(planted['sector']) and
                abs(ev['center'] - planted['center']) <= planted['width_h'] / 48):
                matched_scores.append(alert['score'])
                break
    best = max(matched_scores, default=0.0)
    trials.append({'sign': sign, 'pass': bool(best >= 12.0), 'matched_alerts': len(matched_scores)})

assert sum(t['sign'] == 'native' for t in trials) == 6
assert sum(t['sign'] == 'flipped' for t in trials) == 6
passed = sum(t['pass'] for t in trials)
summary = {
    'source': '056e saved DEV controls and easy trials, read only',
    'cut': CUT,
    'cut_source': 'flipped arm calibrated stock cut, budget 32',
    'comparison': 'strict score > cut; easy trial additionally needs matching score >= 12',
    'native_control_stock_candidates': native_stock_candidates,
    'native_control_alarms_above_cut': native_alarm_count,
    'easy_trials': len(trials),
    'easy_passed': passed,
    'easy_gate': 'PASS' if passed == 12 else 'FAIL',
    'weak_and_check_opened': False,
}
OUT.mkdir(parents=True, exist_ok=True)
(OUT / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8', newline='\n')
print(json.dumps(summary, indent=2))
