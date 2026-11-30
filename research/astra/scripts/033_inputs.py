"""Guarded inputs for the saved replays."""
import importlib
import json
import os
from pathlib import Path
import re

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


def reference_path(guard, campaign, row):
    """The only file a manifest row may name: <data>/<campaign>/<tic>/<plain file name>, and the manifest's own path must be that file.

    FIX 107 (30 Nov 2026, after D2 ended; D2 ran the version in commit 033f71a7). Before it, a full path in the file column replaced
    the campaign and star folders, and the path column was never compared.
    """
    tic, name, own = str(row.tic), row.file, row.path
    if not re.fullmatch('[0-9]+', tic):
        raise PermissionError('Reference star is not a plain number')
    if not isinstance(name, str) or not re.fullmatch('[A-Za-z0-9_][A-Za-z0-9_.-]*[.]fits', name):
        raise PermissionError('Reference file is not a plain FITS name')
    path = H.DATA / campaign / tic / name
    expected = guard.data / campaign / tic / name
    if not path.is_file() or path.resolve() != expected:
        raise PermissionError('Reference path escape or missing file')
    if not isinstance(own, str) or not Path(own).is_absolute():
        raise PermissionError('Manifest path is not a full path')
    # The text must be the same file, not only a link to it. H.DATA can be the worktree's link to the real data folder.
    same = lambda a, b: os.path.normcase(os.path.normpath(str(a))) == os.path.normcase(os.path.normpath(str(b)))
    if not (same(own, expected) or same(own, path)):
        raise PermissionError('Manifest path names another file')
    return path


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
            refs.setdefault(int(os.path.basename(str(r.file)).split('-s')[1][:4]), r)
    refs = {sec: reference_path(guard, campaign, r) for sec, r in refs.items()}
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
