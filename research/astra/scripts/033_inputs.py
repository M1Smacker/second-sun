"""Guarded inputs for the saved replays."""
import importlib
import json

H=importlib.import_module('033_harness')
KINDS=('groups','groups_sap')


def read(guard,path,brief):
    root=guard.data/'astra'/brief
    if not path.resolve().is_relative_to(root):
        raise PermissionError('Saved input escapes its brief directory')
    guard.reads.add(path.resolve())
    return path.read_text(encoding='utf-8')


def t156_rows(guard,campaign):
    root=H.OUT.with_name('003')
    for path in sorted(root.glob(f'workers/{campaign}-*/results-*.jsonl')):
        for line in read(guard,path,'003').splitlines():
            row=json.loads(line)
            if row['campaign']!=campaign or str(row['star']) not in guard.seen[campaign]:
                raise PermissionError('T156 draw outside design')
            yield row,path.parent


def frozen_dump_references(guard, campaign, S2, manifest):
    """Use the frozen code's own reference star in each sector (its first SPOC manifest row).

    Claude, 30 Nov 2026. AGENTS rule 2 allows these files for momentum-dump times only, so a
    reference can be opened only while S2.dumps_for runs. A design-only reference gives dump
    times on another star's clock, which changed the dump flag of 3 of 585 replayed groups.
    """
    if campaign not in guard.seen:
        raise PermissionError('Unsupported campaign')
    refs = {}
    for r in manifest.drop_duplicates('file').itertuples():
        if r.author == 'SPOC':
            refs.setdefault(int(r.file.split('-s')[1][:4]), H.DATA / campaign / str(r.tic) / r.file)
    for path in refs.values():
        if path.resolve() != guard.data / path.relative_to(H.DATA):
            raise PermissionError('Reference path escape')
    S2.S['spoc_by_sector'] = {sec: str(path) for sec, path in refs.items()}
    read_dumps = S2.dumps_for

    def dumps_for(sector):
        path = refs[sector].resolve() if sector in refs else None
        opened = path is not None and path not in guard.reads
        if opened:
            guard.reads.add(path)
        try:
            return read_dumps(sector)
        finally:
            if opened:
                guard.reads.discard(path)
    S2.dumps_for = dumps_for
