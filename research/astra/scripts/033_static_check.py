"""Prelaunch syntax and scope checks; these do not establish scientific correctness."""
import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(r'D:\second-sun-astra')
OUT = ROOT/'data/astra/033'


def main():
    paths = list((ROOT/'research/astra/scripts').glob('033*.py'))
    for path in paths:
        tree = ast.parse(path.read_text(encoding='utf-8'))
        for node in ast.walk(tree):
            if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute) and node.func.attr=='import_module':
                if node.args and isinstance(node.args[0],ast.Constant):
                    assert not str(node.args[0].value).startswith('031')
    assert not (OUT/'chosen.json').exists(), 'Prelaunch already has a threshold choice'
    assert not (OUT/'fresh-new').exists() and not (OUT/'T156-new').exists()
    copies = list((OUT/'source').glob('*.py'))
    for path in copies:
        ast.parse(path.read_text(encoding='utf-8'))
    result = dict(status='passed',script_parses=len(paths),private_module_parses=len(copies),
                  no_D1_imports=True,no_new_draws_or_threshold=True)
    (OUT/'static-check.json').write_text(json.dumps(result),encoding='utf-8')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
