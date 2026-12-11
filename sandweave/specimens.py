import json
from pathlib import Path
from .artifact import deliver
from .examples import source
from .sourceform import to_map


def main():
    target = Path(__file__).resolve().parent.parent / 'specimens'
    target.mkdir(exist_ok=True)
    for name, revision, mode in [('north', 1, 'auto'), ('north-flat', 1, 'flat'),
                                    ('north-runs', 1, 'runs'), ('repeat', 3, 'auto'), ('later', 5, 'auto')]:
        doc = source(revision)
        (target / (name + '.json')).write_text(json.dumps(doc, ensure_ascii=False, indent=2) + '\n')
        (target / (name + '.swm')).write_bytes(deliver(to_map(doc), mode))
    original = (target / 'north.swm').read_bytes()
    (target / 'clipped.swm').write_bytes(original[:-3])
    (target / 'wrong-mark.swm').write_bytes(b'NONE' + original[4:])


if __name__ == '__main__':
    main()
