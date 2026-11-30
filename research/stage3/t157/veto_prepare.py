"""T157 veto price: a private copy of F4's copy of the Codex 023 scorer, with three options added at the end (rules: T157-VETO-PRICE-RULES).
It imports nothing from F4. It starts from the same 023 sources, makes the same edits as f4_prepare.py, then adds p1_veto off, orbit_lock off and
both off. Output: data/astra/claude-t157. No pipeline, Astra or F4 file is changed."""
from pathlib import Path

SRC = Path(r"D:/second-sun/research/astra/scripts")
OUT = Path(r"D:/second-sun/data/t157-veto")
OUT.mkdir(exist_ok=True)


def rep(text, old, new, n=1):
    assert text.count(old) == n, (old, text.count(old))
    return text.replace(old, new)


h = (SRC / "023_harness.py").read_text(encoding="utf-8")
h = rep(h, 'OUT = DATA / "astra" / "023"', 'OUT = DATA / "astra" / "claude-t157"')
h = rep(h, 'self.data / "astra" / "023"', 'self.data / "astra" / "claude-t157"')
h = rep(h, 'COPIES = Path(__file__).resolve().with_name("harness") / "sprint023"', 'COPIES = Path("D:/second-sun-astra/research/astra/scripts/harness/sprint023")')
(OUT / "023_harness.py").write_text(h, encoding="utf-8")
for name in ("023_inputs.py", "023_outputs.py", "023_scoring_rules.py"):
    (OUT / name).write_text((SRC / name).read_text(encoding="utf-8"), encoding="utf-8")
s = (SRC / "023_score.py").read_text(encoding="utf-8")
s = rep(s, "    baseline = tier_of(event) in S.TIERS\n", "    baseline = tier_of(event) in S.TIERS\n    base_event = dict(event)\n")
s = rep(s, "    return [baseline, baseline and within_cap, shaped, shaped and within_cap]\n",
"""    extras = []
    for change in (dict(step=False), dict(ramp=False), dict(step=False, ramp=False), dict(repeater=False), dict(dominated=False),
                   dict(common=False, burst=False), dict(flipmatch=False), dict(c5=False), dict(ecl_overlap=False),
                   dict(gap_dump=known or 'gap edge' in flags), dict(gap_dump=known or 'momentum dump' in flags), dict(gap_dump=known),
                   dict(p1_veto=False), dict(orbit_lock=False), dict(p1_veto=False, orbit_lock=False)):
        ok = tier_of(dict(base_event, **change)) in S.TIERS
        extras += [ok, ok and within_cap]
    return [baseline, baseline and within_cap, shaped, shaped and within_cap] + extras
""")
s = rep(s, "INDICES = {'V0': (0, 1, 2, 3), 'V1': (4, 6), 'V2': (5, 7)}",
"""INDICES = {'V0': tuple(range(34)), 'V1': (4, 6), 'V2': (5, 7)}
FNAMES = ['step', 'ramp', 'step+ramp', 'repeater', 'dominated', 'common', 'flipmatch', 'c5', 'ecl_overlap', 'dump-text', 'gap-edge', 'dump+gap',
          'p1_veto', 'orbit_lock', 'p1_veto+orbit_lock']
FCONF = ['B', 'B+C96', 'B+DS', 'B+C96+DS'] + [x for n in FNAMES for x in (f'B-{n}', f'B+C96-{n}')]""")
s = rep(s, "configs=[CONFIGS[i] for i in INDICES[mode]]", "configs=FCONF")
(OUT / "t157_score.py").write_text(s, encoding="utf-8")
print("prepared", sorted(p.name for p in OUT.iterdir()))
