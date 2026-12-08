"""Bounded metadata/source checks and actual authorization refusal, no science.

Run project Python -I -B. Never reads FITS or seed contents, changes sealed
sources, invokes the unsafe legacy full verifier, or bypasses authorization.
"""
import hashlib
import importlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'data/astra/048k'
REF = '649b27e5a21645c3bf788e76afa27e96924ef423'
SEAL_HASH = 'f5f378aa34bf6e13f07254faf7305dc9969800148eacbf3ad311aa5dce8cb382'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def git(*args):
    return subprocess.run(['git', *args], cwd=ROOT, capture_output=True,
                          check=True).stdout


def main():
    assert sys.flags.isolated and sys.dont_write_bytecode
    print('ROOT=' + str(ROOT), 'OUTPUT=' + str(OUT), flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    assert git('branch', '--show-current').strip() == b'astra/048k-k-run'
    git('merge-base', '--is-ancestor', REF, 'main')
    seal_path = ROOT / 'data/astra/048j/execution-seal.json'
    assert digest(seal_path) == SEAL_HASH
    seal = read(seal_path)
    assert seal['status'] == 'QUALIFIED_AWAITING_CLAUDE_MERGE'
    assert all(v is True for v in seal['qualification'].values())
    source_byte_mismatches, merged_mismatches = [], []
    for name, expected in seal['sources'].items():
        assert name.startswith('research/astra/scripts/') and name.endswith('.py')
        local = (ROOT / name).read_bytes()
        if hashlib.sha256(local).hexdigest() != expected:
            source_byte_mismatches.append(name)
        if local.replace(b'\r\n', b'\n') != git('show', REF + ':' + name).replace(b'\r\n', b'\n'):
            merged_mismatches.append(name)
    evidence_mismatches = [name for name, h in seal['qualification_evidence_sha256'].items()
                           if digest(seal_path.parent / name) != h]
    assert not merged_mismatches and not evidence_mismatches
    package_path = ROOT / 'data/astra/045/package.json'
    package_hash = digest(package_path)
    assert package_hash == '13e895f60d0e42992142665dec7999650887b78ec762758ade85276611bde4c8'
    package = read(package_path)
    artifact_mismatches = []
    for name, expected in package['artifacts'].items():
        assert Path(name).name == name and 'seed' not in name.lower()
        if digest(package_path.parent / name) != expected:
            artifact_mismatches.append(name)
    assert not artifact_mismatches
    protocol = ROOT / 'research/astra/k-confirmation'
    protocol_mismatches = []
    for path in sorted(protocol.glob('*.md')):
        relative = path.relative_to(ROOT).as_posix()
        if path.read_bytes() != git('show', REF + ':' + relative):
            protocol_mismatches.append(path.name)
    # Only read metadata keys. Never open restricted references here.
    pins = read(ROOT / 'data/astra/045/input-hashes.json')
    overlap = set(seal['dump-only-references']) & (set(pins['files']) | set(pins['sources']))
    sys.path.insert(0, str(ROOT / 'research/astra/scripts'))
    run = importlib.import_module('045h_run')
    try:
        run.authorize(REF)
    except RuntimeError as error:
        refusal = str(error)
        assert refusal == run.PRESEED_BLOCKER
    else:
        raise AssertionError('Expected sealed authorization refusal absent')
    old_argv = sys.argv
    try:
        sys.argv = ['045h_run.py', 'run', '--merged-ref', REF,
                    '--workers', '7', '--output', 'data/astra/048k']
        try:
            run.main()
        except PermissionError as error:
            output_refusal = str(error)
            assert output_refusal == 'Only 045h output permitted'
        else:
            raise AssertionError('Expected output boundary refusal absent')
    finally:
        sys.argv = old_argv
    existence = {folder: {name: (ROOT / 'data/astra' / folder / name).exists()
                          for name in ('seed.bin', 'seed-journal.json')}
                 for folder in ('045', '045h', '048j', '048k')}
    result = dict(status='STOPPED_PRESEED', merge=REF,
        execution_seal_sha256=SEAL_HASH, package_sha256=package_hash,
        source_count=len(seal['sources']), source_byte_mismatches=source_byte_mismatches,
        merged_source_mismatches=merged_mismatches,
        qualification_evidence_checked=len(seal['qualification_evidence_sha256']),
        qualification_evidence_mismatches=evidence_mismatches,
        package_artifacts_checked=len(package['artifacts']),
        package_artifact_mismatches=artifact_mismatches,
        exact_protocol_mismatches=protocol_mismatches,
        general_manifest_entries=len(seal['sha256']),
        dump_only_entries=len(seal['dump-only-references']),
        legacy_verifier_direct_dump_reads_if_invoked=len(overlap),
        authorization_runtime_refusal=refusal, cli_output_runtime_refusal=output_refusal,
        seed_metadata_exists=existence, seed_contents_accessed=False,
        seed_created=False, science_imported=False, confirmation_launched=False,
        sealed_sources_edited=False, eol_restoration_performed=False,
        full_input_byte_scan_performed=False, independent_review=False)
    (OUT / 'preseed-check.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result), flush=True)


if __name__ == '__main__':
    main()
