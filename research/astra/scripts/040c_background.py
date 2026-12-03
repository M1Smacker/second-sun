"""040b background replay with its shadowed-document bug fixed, outputs isolated."""
from pathlib import Path
import sys

ROOT = Path('D:/second-sun-astra')
OUT = ROOT/'data/astra/040c'


def main():
    OUT.mkdir(exist_ok=True)
    text = (ROOT/'research/astra/scripts/040b_background.py').read_text(encoding='utf-8')
    text = text.replace("'data/astra/040b'", "'data/astra/040c'")
    text = text.replace("b'\"040b\"'", "b'\"040c\"'")
    text = text.replace("'\"040b\"'", "'\"040c\"'").replace("'data/astra/040b'", "'data/astra/040c'")
    text = text.replace("(OUT/'recount-040b.json')", "(OUT.with_name('040b')/'recount-040b.json')")
    text = text.replace("old = json.loads(old_path", "previous_document = json.loads(old_path")
    text = text.replace("for e in old['candidates']", "for e in previous_document['candidates']")
    text = text.replace('canonical(old,', 'canonical(previous_document,')
    assert 'canonical(old,' not in text
    namespace = {'__name__':'040c_background', '__file__':__file__}
    exec(compile(text, '<040c background>', 'exec'), namespace)
    namespace['main'](*sys.argv[1:])


if __name__ == '__main__':
    main()
