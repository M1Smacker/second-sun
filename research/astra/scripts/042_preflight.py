"""Bounded synthetic reproduction for brief 042; never imports the pipeline.

Run with the project venv Python and -B. No catalogue or light is opened.
Extract only the frozen Ephem class and windows function into isolated namespaces.
This is a failing-regression receipt, not an integrated candidate or bench.
"""
import ast
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "data" / "astra" / "042"
FROZEN = (
    "stage2_search.py", "detect_v2.py", "audit_all.py", "audit_paths.py",
    "common_time.py", "stage3_core.py", "stage3.py", "sap_twin.py",
    "stage3_report.py", "dataset.py", "vopts.py", "petrova_mask.py",
)


def hashes():
    return {name: hashlib.sha256((ROOT / "pipeline" / name).read_bytes()).hexdigest()
            for name in FROZEN}


def extract(filename, name, constants):
    source = (ROOT / "pipeline" / filename).read_text(encoding="utf-8")
    nodes = [n for n in ast.parse(source).body
             if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name == name]
    assert len(nodes) == 1
    module = ast.Module(body=nodes, type_ignores=[])
    scope = {"np": np, **constants}
    exec(compile(module, filename + ":isolated_synthetic", "exec"), scope)
    return scope[name]


class SyntheticTargets:
    def __init__(self, period):
        self.period = period

    def itertuples(self):
        return iter([SimpleNamespace(tic=1, bjd0=57000.,
                                    p_bin_d=self.period, tic_radius_rsun=np.nan)])


def main():
    print("ROOT:", ROOT)
    print("OUTPUT:", OUT)
    print("INPUT: pipeline source only; synthetic objects only; no pipeline imports")
    OUT.mkdir(parents=True, exist_ok=True)
    before = hashes()
    ephem_type = extract("stage3_core.py", "Ephem", {})
    windows = extract("petrova_mask.py", "windows", {"PADF": 1.5})
    failures = {"distance": 0, "overlap": 0}
    controls = 0
    periods = (5., 10., 14., 20., 30., 50.)
    for period in periods:
        ephem = ephem_type(SyntheticTargets(period), {1: (.002, .002)})
        for phase in (.3, .99):
            center = phase * period
            catalogue = dict(P=period, T0=0., wp=.002 * period,
                             ws=.002 * period, phs=phase, eT0=0., eP=0.)
            mask, used_secondary = windows(np.array([center]), catalogue)
            assert used_secondary and mask[0]
            # Independent oracle: explicit centres across adjacent cycles.
            centres = [(cycle + offset) * period
                       for cycle in (-1, 0, 1) for offset in (0., phase)]
            expected = min(abs(center - value) for value in centres)
            assert expected == 0.
            failures["distance"] += not np.isclose(ephem.dist(1, center), expected)
            failures["overlap"] += not ephem.overlap(1, center, 0.)
        assert ephem.dist(1, .5 * period) == 0.
        assert ephem.overlap(1, .5 * period, 0.)
        assert ephem.dist(1, 0.) == 0.
        assert ephem.overlap(1, 0., 0.)
        controls += 1
    assert failures == {"distance": 12, "overlap": 12}, failures
    after = hashes()
    assert before == after
    matches = sorted(str(p.relative_to(ROOT)) for p in (ROOT / "research").rglob("*")
                     if p.is_file() and (p.name in {
                         "clock_contract.py", "dump_clock_v2_red_green.py",
                         "DUMP-FRAME-V2-PROPOSED.patch", "regression_suite.py"}
                         or p.name.startswith(("bug1-", "bug2-", "bug3-", "bug4-"))))
    result = dict(status="reproduced_not_patched", synthetic_cases=12,
                  failed_contract_checks=failures, circular_primary_control_groups=controls,
                  periods_days=periods, local_required_source_matches=matches,
                  frozen_source_sha256=before, frozen_sources_unchanged=True,
                  real_star_sectors=0, bench_run=False, identity_run=False,
                  mutation_run=False, pipeline_imported=False)
    (OUT / "preflight.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "frozen_source_sha256"}, indent=2))


if __name__ == "__main__":
    main()
