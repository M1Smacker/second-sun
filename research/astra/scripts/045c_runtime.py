"""Guarded raw-light qualification adapter for recipe K.

No top-level science imports. Relocate reviewed frozen copies before import;
all output, caches and temporary files stay in 045c. Never import live pipeline.
"""
import ast
from collections import defaultdict
import hashlib
import json
import math
import os
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import importlib
U = importlib.import_module('045c_common')
ROOT, OUT = U.ROOT, U.OUT


def physical_guard():
    """Pure metadata assessment before ANY science package loads."""
    import csv
    path = ROOT/'research/astra/tools/fence_catalog_check.py'
    spec = importlib.util.spec_from_file_location('fence045c', path)
    F = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = F
    spec.loader.exec_module(F)
    base = path.parent/'fence_catalog'
    def rows(name):
        with (base/name).open(encoding='utf-8-sig') as stream:
            return list(csv.DictReader(line for line in stream
                                       if line.strip() and not line.startswith('#')))
    cohort = F.load_cohorts((ROOT/'targets/r1_targets.csv').read_bytes())
    metadata = F.load_metadata((base/'r1_crossmatch_2026-12-03.csv').read_bytes())
    positions = frozenset(int(r['tic']) for r in rows('position_only_2026-12-03.csv'))
    checked = F.assess(cohort, metadata, positions)
    if checked.unresolved:
        raise PermissionError('Incomplete physical identities')
    quarantine = {int(r['design_tic']) for r in rows('scene_quarantine_2026-12-03.csv')}
    clean = {i for i, c in cohort.items() if c == 'design'}-checked.unsafe_design-quarantine
    hosts = U.read(ROOT/'data/astra/045/hosts.json')
    if clean != {int(h['tic']) for h in hosts} or len(clean) != 696:
        raise PermissionError('Physical population changed')
    return clean, metadata, F, hosts


def module(name, text):
    result = types.ModuleType(name)
    result.__file__ = str(HERE/(name+'.py'))
    sys.modules[name] = result
    exec(compile(text, result.__file__, 'exec'), result.__dict__)
    return result


def prepare_sources():
    clean, metadata, F, hosts = physical_guard()
    source = ROOT/'research/astra/petrova-next/candidates/baseline'
    code = OUT/'source'
    code.mkdir(parents=True, exist_ok=True)
    pins = U.read(ROOT/'data/astra/045/input-hashes.json')['sources']
    receipt = {}
    for path in sorted(source.glob('*.py')):
        relative = path.relative_to(ROOT).as_posix()
        if U.digest(path) != pins[relative]:
            raise RuntimeError('Frozen reference source differs from input seal')
        text = path.read_text(encoding='utf-8')
        text = text.replace('D:\\second-sun-astra', 'D:\\second-sun-astra2')
        text = text.replace('D:/second-sun-astra', 'D:/second-sun-astra2')
        ast.parse(text)
        dest = code/path.name
        content = text.encode('utf-8')
        if dest.exists() and dest.read_bytes() != content:
            raise RuntimeError('Existing frozen runtime copy changed')
        if not dest.exists():
            dest.write_bytes(content)
        receipt[path.name] = hashlib.sha256(content).hexdigest()
    U.save('runtime-source-receipt.json', receipt)
    return clean, metadata, F, hosts, code


class Runtime:
    def __init__(self, campaign):
        clean, self.metadata, self.F, hosts, code = prepare_sources()
        self.hosts = [h for h in hosts if h['campaign'] == campaign]
        self.campaign = campaign
        self.visits = U.read(ROOT/'data/astra/045/visits.json')
        self.pins = U.read(ROOT/'data/astra/045/input-hashes.json')['files']
        self.listed = {v['path']:v for v in self.visits if v['available']}
        os.environ.update(SS_SET=campaign, VESPER_OPTS='c6,p1', NUMBA_NUM_THREADS='2',
                          OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1')
        text = (HERE/'033_harness.py').read_text(encoding='utf-8')
        text = text[:text.index('\n\ndef smoke(')]
        text = text.replace('D:\\second-sun-astra', 'D:\\second-sun-astra2')
        text = text.replace('"033"', '"045c"').replace('data/astra/033', 'data/astra/045c')
        start = text.index('        provenance = json.loads(')
        end = text.index('        sys.path.insert', start)
        text = text[:start]+'        provenance = {}\n'+text[end:]
        H = module('033_harness', text)
        H.COPIES = code
        self.guard = H.Guard()
        for c in self.guard.seen:
            self.guard.seen[c] &= set(map(str, clean))
        self.guard.start()
        self.guard.allow_machine_inputs(campaign)
        # No science import occurs above this line.
        import numpy as np
        import pandas as pd
        from astropy.io import fits
        import stage2_search as S2
        import stage3 as S3
        import stage3_core as C
        import stage3_report as R
        import sap_twin as T
        if not all(Path(m.__file__).parent == code for m in (S2, S3, C, R, T)):
            raise PermissionError('A science module came from outside guarded copies')
        self.np, self.pd, self.fits = np, pd, fits
        self.S2, self.S3, self.C, self.R, self.T = S2, S3, C, R, T
        S3._init3(OUT/'runtime'/campaign, campaign, C.GRID_V5)
        D = U.load('033_inputs')
        D.frozen_dump_references(self.guard, campaign, S2, pd.read_csv(C.MANIFEST))
        best = pd.read_csv(C.BEST)
        self.best = {(int(r.tic), int(r.sector)):r.product for r in best.itertuples()}
        self.valid = set()
        self.by_visit = defaultdict(list)
        for v in self.visits:
            if v['campaign'] == campaign and v['available']:
                if int(v['tic']) not in clean:
                    raise PermissionError('Sealed visit outside clean population')
                self.by_visit[int(v['tic']), int(v['sector'])].append(v)
        self.raw_load = S2.load
        self.active, self.sign, self.depth = (), 0, 0.
        def load(path, info=False):
            self.check_file(Path(str(path).removesuffix(T.SUFFIX)))
            result = self.raw_load(path, info=info)
            if not self.sign:
                return result
            t, flux = result[:2]
            flux = flux.copy()
            for center, duration in self.active:
                flux -= self.sign*self.depth*np.clip(
                    (duration/2-abs(t-center))/(.1*duration), 0, 1)
            return t, flux, *result[2:]
        S2.load = load

    def check_file(self, path):
        relative = path.relative_to(ROOT).as_posix()
        v = self.listed.get(relative)
        if (v is None or v['campaign'] != self.campaign
                or str(path.name) != v['file']
                or path.resolve() != (ROOT/'data').resolve()/self.campaign/v['tic']/v['file']):
            raise PermissionError('Unlisted or escaped FITS')
        self.guard.allow_design_file(path)
        if relative not in self.valid:
            if path.stat().st_size != v['bytes'] or U.digest(path) != self.pins[relative]['sha256']:
                raise RuntimeError('Sealed FITS changed')
            with self.fits.open(path, memmap=False, lazy_load_hdus=True) as hdus:
                a, b = hdus[0].header, hdus[1].header
                if int(a.get('TICID', -1)) != int(v['tic']) or int(a.get('SECTOR', -1)) != v['sector']:
                    raise PermissionError('FITS identity/sector mismatch')
                ra, dec = a.get('RA_OBJ', a.get('RA')), a.get('DEC_OBJ', a.get('DEC'))
                if ra is None or dec is None:
                    raise PermissionError('FITS sky position missing')
                if not all(math.isfinite(float(value)) for value in (ra, dec)):
                    raise PermissionError('FITS sky position is not finite')
                pos = self.F.Row(int(v['tic']), float(ra), float(dec))
                if self.F.separation_arcsec(pos, self.metadata[int(v['tic'])]) > self.F.LIMIT_ARCSEC+self.F.EPS:
                    raise PermissionError('FITS sky identity mismatch')
                if (float(b.get('BJDREFI', 0))+float(b.get('BJDREFF', 0)) != 2457000
                        or b.get('TIMESYS') != 'TDB' or b.get('TIMEUNIT') != 'd'):
                    raise PermissionError('Unsupported FITS clock')
            self.valid.add(relative)
        return v

    def passes(self, star, sector):
        items = self.by_visit[star, sector]
        paths, families = [], {}
        for v in items:
            path = ROOT/v['path']
            self.check_file(path)
            paths.append(str(path))
            families[path.name] = v['author']
        if not paths:
            raise RuntimeError('No listed available products')
        twins = self.T.twin_groups([(star, sector, paths)], self.best, families)
        return [('groups', paths)]+([('groups_sap', twins[0][2])] if twins else [])

    def generate(self, destination, star, sector, active=(), sign=0, depth=0.):
        self.active, self.sign, self.depth = active, sign, depth
        results = []
        try:
            for kind, paths in self.passes(star, sector):
                folder = OUT/destination/kind
                folder.mkdir(parents=True, exist_ok=True)
                self.S2.GROUPS = folder
                output = Path(self.S3.do_group3((star, sector, paths)))
                if kind == 'groups_sap':
                    self.S3.add_pdc((str(output), [p.removesuffix(self.T.SUFFIX) for p in paths],
                                      self.best.get((star, sector))))
                group = U.read(output)
                if (int(group['tic']), int(group['sector'])) != (star, sector):
                    raise RuntimeError('Generated group identity mismatch')
                if any(str(m.get('status', '')).startswith('ERROR') for m in group['meta']):
                    raise RuntimeError('Raw preparation failed; no score assigned')
                results.append((kind, group, output.relative_to(OUT).as_posix()))
        finally:
            self.active, self.sign = (), 0
        return results


if __name__ == '__main__':
    if not sys.flags.isolated or not sys.dont_write_bytecode:
        raise RuntimeError('Use project Python -I -B')
    print('ROOT='+str(ROOT), 'OUTPUT='+str(OUT), flush=True)
    clean, metadata, F, hosts, code = prepare_sources()
    print(json.dumps(dict(clean_hosts=len(clean), relocated_sources=len(list(code.glob('*.py'))),
                          science_imported=False, seed_accessed=False)))
