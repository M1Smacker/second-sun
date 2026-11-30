"""Detached, sequential synthetic runs; two numerical threads, no pipeline."""
import datetime
import json
from pathlib import Path
import subprocess
import sys

root=Path(__file__).resolve().parents[3]
out=root/'data/astra/039'
out.mkdir(parents=True,exist_ok=True)
progress=out/'progress.json'
state={'status':'running','expected_duration_minutes':12,
       'expected_finish':(datetime.datetime.now().astimezone()+datetime.timedelta(minutes=12)).isoformat()}
progress.write_text(json.dumps(state),encoding='utf-8')
try:
    for name,arguments in [('baseline',['--seeds','30']),('ablations',['--seeds','6','--ablations'])]:
        with (out/(name+'.log')).open('w',encoding='utf-8') as log:
            subprocess.run([sys.executable,'-I','-B',str(root/'research/astra/scripts/039_pixel_bias.py'),*arguments],stdout=log,stderr=subprocess.STDOUT,check=True)
    state['status']='complete'
except Exception as exc:
    state.update(status='failed',error=repr(exc))
progress.write_text(json.dumps(state),encoding='utf-8')
