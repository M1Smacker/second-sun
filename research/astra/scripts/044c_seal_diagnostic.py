"""Diagnose a refused input seal without opening photometry or changing inputs.

Run with project Python -I -B. All output is confined to data/astra/044c.
"""
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'data/astra/044c'
REF = '4a33391f97389037e64006eac7ebf8dada080aff'


def digest(value):
    return hashlib.sha256(value).hexdigest()


def committed(relative):
    return subprocess.run(
        ['git', 'show', REF + ':' + relative], cwd=ROOT, check=True,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout


def main():
    print('ROOT=' + str(ROOT))
    print('OUTPUT=' + str(OUT))
    package_bytes = (ROOT / 'data/astra/044b/package.json').read_bytes()
    package = json.loads(package_bytes)
    protocol = 'research/astra/t192/PREREG.md'
    source_failures, artifact_failures, merged_failures = [], [], []
    for relative, expected in package['source_hashes'].items():
        current = (ROOT / relative).read_bytes()
        if digest(current) != expected:
            source_failures.append(relative)
        if relative.startswith(('research/', 'pipeline/', 'targets/')):
            sealed = committed(relative)
            if current != sealed:
                merged_failures.append(dict(
                    path=relative, current_sha256=digest(current),
                    merged_sha256=digest(sealed), current_bytes=len(current),
                    merged_bytes=len(sealed), equal_after_crlf_normalization=(
                        current.replace(b'\r\n', b'\n') == sealed.replace(b'\r\n', b'\n'))))
    for name, expected in package['artifacts'].items():
        if digest((ROOT / 'data/astra/044b' / name).read_bytes()) != expected:
            artifact_failures.append(name)
    result = dict(
        merged_ref=REF, protocol_equal=(ROOT / protocol).read_bytes() == committed(protocol),
        package_sha256=digest(package_bytes),
        source_hashes_checked=len(package['source_hashes']),
        source_lock_mismatches=source_failures,
        artifacts_checked=len(package['artifacts']), artifact_mismatches=artifact_failures,
        merged_source_mismatches=merged_failures,
        science_started=False)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'seal-diagnostic.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
