"""Summarize completed synthetic evidence and finalize the requested report."""
import os
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMBA_NUM_THREADS'):
    os.environ[key]='2'
import ast
import hashlib
import json
from pathlib import Path
import numpy as np

root=Path(__file__).resolve().parents[3]
out=root/'data/astra/039'
assert json.loads((out/'progress.json').read_text(encoding='utf-8'))['status']=='complete'
base=json.loads((out/'baseline.json').read_text(encoding='utf-8'))
abl=json.loads((out/'ablations.json').read_text(encoding='utf-8'))
rows=base['rows']
assert len(rows)==60 and len({r['seed'] for r in rows})==30
assert base['source_sha256']==abl['source_sha256']==hashlib.sha256((root/'research/stage3/t169/pixel_light.py').read_bytes()).hexdigest()
for r in rows+abl['rows']:
    assert abs(r['output']-(1+r['offset']-r['means']-r['slopes']))<1e-9

def median(rs,key):
    return float(np.median([r[key] for r in rs]))

lines=['## Completed numerical evidence','',
       'CONFIRMED: independent raw-unit ridge fits reproduce the stopped experiment. The new generator preserves the original random draw order, but the ridge calculation and box contrast are independently implemented. Three pure source functions were AST-copied solely for a seed-1 cross-check; the original module, maker, test driver, pipeline and real modes were never executed.', '',
       f"Original source SHA-256: `{base['source_sha256']}`. This pins source identity, not correctness.", '',
       '| Ensemble | Sign | Median kept (%) | Minimum to maximum (%) | 5th to 95th percentile (%) |',
       '|---|---|---:|---:|---:|']
for limit in (6,30):
    for sign in (1,-1):
        values=np.array([r['output'] for r in rows if r['sign']==sign and r['seed']<=limit])*100
        q=np.quantile(values,[0,.05,.5,.95,1])
        lines.append(f"| Seeds 1 to {limit} | {'dip' if sign==1 else 'upside-down'} | {q[2]:.6f} | {q[0]:.6f} to {q[4]:.6f} | {q[1]:.6f} to {q[3]:.6f} |")
lines+=['','These are spreads over synthetic noise/field seeds, not confidence intervals for real stars. All use the original 13-hour injection geometry. The 30-seed extension was specified before running; no seed was removed.', '',
        '| Seed | Original dip (%) | Original upside-down (%) | Protected dip (%) | Protected upside-down (%) |',
        '|---:|---:|---:|---:|---:|']
for seed in range(1,31):
    pair={r['sign']:r for r in rows if r['seed']==seed}
    lines.append(f"| {seed} | {100*pair[1]['output']:.6f} | {100*pair[-1]['output']:.6f} | {100*pair[1]['protected']:.6f} | {100*pair[-1]['protected']:.6f} |")

lines+=['','### Causal decomposition and falsification','',
        'In raw aperture units the model output is `target + median - training_mean - fitted_slopes`. Apply the same inside-minus-reference contrast to each paired difference. The median term is constant and cancels. This is an exact additive decomposition, checked numerically on every baseline and ablation row. With no predictors at all, an independent scalar calculation gives **101.430569685%** on the old reference and exactly **100%** on the protected reference. It uses no pixels or ridge solver.', '',
        '| Component added to 100% | Dip median (percentage points) | Upside-down median (percentage points) |',
        '|---|---:|---:|']
for key,label,sign in [('offset','Median offset',1),('means','Daily training mean',-1),('slopes','Predictor slope response',-1)]:
    lines.append(f"| {label} | {sign*100*median([r for r in rows if r['sign']==1],key):.9f} | {sign*100*median([r for r in rows if r['sign']==-1],key):.9f} |")
lines+=['','Medians of components need not add to the median of the sum; the identity is tested per row. A disagreement with the independent reference fit, a nonzero median-offset contrast, failure of the additive identity, or persistence of the excess after removing exposed reference days would have contradicted this explanation.', '',
        '### One-change controls on the original six seeds','',
        '| Change | Old contrast dip / upside-down (%) | Protected contrast dip / upside-down (%) |',
        '|---|---:|---:|']
for mode in dict.fromkeys(r['mode'] for r in abl['rows']):
    pair={s:[r for r in abl['rows'] if r['mode']==mode and r['sign']==s] for s in (1,-1)}
    lines.append(f"| `{mode}` | {100*median(pair[1],'output'):.6f} / {100*median(pair[-1],'output'):.6f} | {100*median(pair[1],'protected'):.6f} / {100*median(pair[-1],'protected'):.6f} |")
pair={s:[r for r in rows if r['seed']<=6 and r['sign']==s] for s in (1,-1)}
lines.append(f"| Hold training mean fixed in paired contrast | {100*median(pair[1],'fixed_training_mean'):.6f} / {100*median(pair[-1],'fixed_training_mean'):.6f} | Not a production correction |")
changed=sum(r['choices_changed'] for r in rows)
lines+=['',f'Baseline predictor ordering changed in **{changed} positions across 60 signed runs**. Ordered positions do not establish membership changes; use `039_predictor_sets.py` to check sets separately. The frozen-median/choice control is a predictor-scale control only where baseline membership is unchanged, apart from mathematically irrelevant column ordering. Target median scaling is eliminated algebraically by the independent raw-unit regression, which still reproduces the bias. The `no_shared` control regenerates photon-noise draws because its generator skips the shared-noise draws; it is a distributional control, not a perfectly paired one-factor intervention, and is not used to establish causality.', '',
        '| Hypothesis | What would have refuted it | Interpretation |',
        '|---|---|---|',
        '| Global median normalization causes the residual excess | Raw-unit fit and zero median contrast still show the excess | Refuted as the remaining main cause |',
        '| Daily training means contaminate the reference | Scalar intercept-only calculation gives no excess, or held-mean contrast removes none | Supported by independent scalar calculation and component subtraction |',
        '| Background step is necessary | Bias remains without background subtraction | Check the no-background row; it is not necessary |',
        '| Predictor choice or injected wings are necessary | Bias remains with index predictors or no injected wings outside the aperture | Check those rows; neither is necessary |',
        '| One ridge strength alone causes the excess | Bias survives the fixed 0.001 and 10 controls | Check ridge rows; do not select a new strength from them |',
        '| Photon noise or shared systematics alone creates it | Intercept-only noiseless model reproduces most of it | Refuted as a necessary cause; slopes/noise affect the smaller residual |',
        '| The measurement reference is the source of inflation | Protected-reference contrast still has systematic excess | Tested on every seed and both signs |', '',
        'The changes are diagnostic controls, not candidates selected for a new trial. The wings control removes only the planted signal outside the 3 x 3 aperture; it leaves the unplanted scene unchanged. Held training means are an oracle paired-injection diagnostic, not an implementable unknown-event photometry rule.', '',
        '### Smallest correction and deliberately broken version','',
        'Implementation: `measure(..., protected=True)` in `039_pixel_bias.py`. For each day, reconstruct exactly the extraction training mask. Remove that day from the nearby reference if any training timestamp lies in the known injection support. Preserve the existing 5/20 frame minima: the fixed-geometry harness asserts them; the geometry check records unavailable cases. A reusable successor should return unavailable if they fail. This is a correction to the retention diagnostic only. It uses known synthetic injection support and makes no proposal to use unknown real event times.', '']
checks={}
for sign in (1,-1):
    rs=[r for r in rows if r['sign']==sign]
    values=np.array([r['protected'] for r in rs])
    passed=int(np.sum(np.abs(values-1)<=.01))
    checks[str(sign)]=dict(protected_passes=passed,total=30,
                           original_mutant_median_rejected=abs(median(rs,'output')-1)>.01)
    lines.append(f"- {'Dip' if sign==1 else 'Upside-down'}: protected median **{100*np.median(values):.6f}%**, range **{100*values.min():.6f}% to {100*values.max():.6f}%**; **{passed}/30** individual seeds within the unchanged 1% tolerance.")
lines+=['',
        'Mutation: deliberately remove the reference eligibility guard, restoring the original reference windows on the identical fitted arrays. The original-contrast ensemble medians above are rejected by the same 1% check in both signs. This is an executed measurement-path mutation, not a different seed or threshold. The separate leaky-training row supplies a model-path negative control. Neither mutation is a new T169 verdict.', '',
        'Coverage limitation: the original geometry retains only **21** reference frames, down from 144. The independent intercept-only geometry script checks 5, 8 and 13 hours at four day phases: all 12 remain measurable and return 100%. At 20 hours, three of four phases leave fewer than 20 reference frames and must be unavailable. Those phase checks are analytic, not full pixel fits. The correction does not erase off-dip brightening in the extracted light; its shape and effect on the actual downstream detector remain untested.', '',
        '### Executed checks and artifacts','',
        '- Independent pixel fits: 30 baseline seeds, both directions; six seeds for nine ablations, both directions; baseline plus planted and unplanted fits for each setting.',
        '- Seed-1 reference agreement and per-row component identity assertions; scalar intercept reproduction; nine toy source-audit counterexamples; 16 analytic duration/phase checks.',
        '- Numeric outputs: `data/astra/039/baseline.json`, `ablations.json`, `audit_checks.json`, `geometry.json`, `validation.json`, and the two run logs. Only synthetic data is stored.',
        '- Reproduce the main sweep: `D:\\second-sun\\.venv\\Scripts\\python.exe -I -B research/astra/scripts/039_run.py`. Run `039_audit_checks.py` and `039_geometry.py` with the same interpreter for the independent counterexamples. No original pipeline or real-data mode is needed.', '',
        f"The numerical sweep took {base['seconds']:.1f} seconds for baseline and {abl['seconds']:.1f} seconds for ablations. No healthy-job progress or result file was polled.", '']
checks['source_sha256']=base['source_sha256']
checks['baseline_choices_changed']=changed
checks['seed1_max_reference_error']=max(r.get('max_reference_error',0) for r in rows)
checks['parsed_scripts']=[]
for path in sorted((root/'research/astra/scripts').glob('039_*.py')):
    ast.parse(path.read_text(encoding='utf-8'))
    checks['parsed_scripts'].append(path.name)
checks['all_30_seed_corrections_within_one_percent']=all(checks[str(s)]['protected_passes']==30 for s in (1,-1))
checks['both_original_mutants_rejected']=all(checks[str(s)]['original_mutant_median_rejected'] for s in (1,-1))
(out/'validation.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
report=root/'research/astra/reports/039-report.md'
text=report.read_text(encoding='utf-8')
start=text.index('**Status:')
end=text.index('## Cause and correction under test')
header='''**Plain verdict: cause found on made-up pixels; ten source issues need resolution or explicit successor rules.** Requested model: gpt-6-astra, medium. Runtime model and effort are not independently exposed. Branch: `astra/039-t170-pixel-light-bias`; no git writes or commits. Cap: 5 weekly points, 1.5 hours, 45 tool calls. Meter unavailable before and after work.

T169 remains stopped. No real pixel, light curve, event, candidate, planet-bench file or `data/t167/` file was opened. No download, pipeline import or original command-line mode was run. The detached sweep started at 07:51 Kuwait on 30 November 2026, with an estimated finish of 08:03 recorded before completion. This report was finalized only after its terminal state was read.

'''
text=text[:start]+header+'\n'.join(lines)+'\n'+text[end:]
text=text.replace('## Cause and correction under test','## Cause and proposed correction')
text=text.replace('CONFIRMED in the initial experiment:','CONFIRMED across the synthetic experiment:')
text=text.replace('at its line 31 and fixes its output root to T167 at line 27','at its line 27 and fixes its output root to T167 at line 23')
assert '\u2013' not in text and '\u2014' not in text
report.write_text(text,encoding='utf-8',newline='\n')
print(json.dumps(checks,indent=2))
print('\n'.join(lines[:18]))
