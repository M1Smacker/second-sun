"""Record fenced open attempts before the existing manifest guard refuses them."""
import json
import os
from pathlib import Path
import sys
import traceback

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'data/astra/048i'
removed = json.loads((OUT/'removed-private.json').read_text(encoding='utf-8'))
denied = {(ROOT/r['path']).resolve():r['path'] for r in removed}
active = False


def audit(event, args):
    global active
    if active or event != 'open' or isinstance(args[0], int):
        return
    path, _, flags = args
    if flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND):
        return
    resolved = Path(os.path.abspath(os.fsdecode(path))).resolve()
    if resolved in denied:
        active = True
        try:
            value = dict(path=denied[resolved], event='attempt_before_OS_open',
                stack=traceback.format_stack(), pid=os.getpid())
            with (OUT/f'removed-attempts-{os.getpid()}.jsonl').open('a', encoding='utf-8') as f:
                f.write(json.dumps(value)+'\n')
        finally:
            active = False


sys.addaudithook(audit)
