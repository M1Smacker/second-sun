"""Exercise frozen SAP merge and cross-sector final tiering on identity rows.

Run project Python -I -B research/astra/scripts/044d_final_identity.py g2|g3.
This is a qualification sample, never a population background or recovery score.
"""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'data/astra/044d'


def main(campaign):
    spec=importlib.util.spec_from_file_location('qualify044d',ROOT/'research/astra/scripts/044d_qualify.py')
    Q=importlib.util.module_from_spec(spec);spec.loader.exec_module(Q)
    Q.seal_check()
    assert Q.read(OUT/('identity-'+campaign+'.json'))['status']=='complete'
    os.environ.update(SS_SET=campaign,NUMBA_NUM_THREADS='2',VESPER_OPTS='c6,p1')
    H=Q.helper('harness');H.COPIES=Q.CODE
    clean,metadata,F=Q.cohort_guard()
    guard=H.Guard()
    for c in guard.seen:guard.seen[c] &= set(map(str,clean))
    guard.start();guard.allow_machine_inputs(campaign)
    import stage3_report as R
    assert Path(R.__file__).parent==Q.CODE
    frames=[]
    for mode in ('reference','disabled'):
        folder=OUT/'identity'/campaign/mode
        (folder/'v7.json').write_text('{}\n',encoding='utf-8')
        ev,meta=R.load(folder/'groups')
        keys=['tic','sector','product','kind','center','dur_h','snr']
        canonical=ev.sort_values(keys).sort_index(axis=1).reset_index(drop=True).to_json(orient='split',double_precision=15)
        frames.append(canonical)
    if frames[0]!=frames[1]:
        raise RuntimeError('Final tier event records differ with lane disabled; STOP')
    result=dict(status='passed',complete_final_records_equal=True,
                final_records=len(ev),record_sha256=hashlib.sha256(frames[0].encode()).hexdigest(),
                finalizer_sha256=Q.sha(Path(__file__)),
                scope='Metadata-selected raw identity sample only. Frozen SAP union, common moment, orbit lock, phase veto and tiering executed. Adopted recipe B and full T156 reproduction remain separate gates.')
    Q.save('final-identity-'+campaign+'.json',result)
    print(json.dumps(result))


if __name__=='__main__':main(sys.argv[1])
