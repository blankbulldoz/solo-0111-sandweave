from dataclasses import dataclass
from hashlib import sha256

from . import rowframe
from .envelope import open_envelope, seal
from .faults import Fault
from .model import Map


@dataclass(frozen=True, slots=True)
class Decoded:
    image: Map
    digest: str
    length: int
    flat_rows: int
    run_rows: int


def decode(data):
    letter = open_envelope(data)
    rows = []
    flat_rows = 0
    for ordinal in range(letter.view.h):
        row, mode = rowframe.decode(letter.rows, ordinal, letter.view.y + ordinal, letter.view.w)
        rows.append(row)
        flat_rows += mode == 0
    letter.rows.row = None
    letter.rows.ended()
    image = Map(letter.panel, letter.revision, letter.full, letter.view, letter.excerpt, tuple(rows))
    return Decoded(image, sha256(data).hexdigest(), len(data), flat_rows, image.view.h - flat_rows)


def encode(image, mode='auto'):
    if mode not in ('auto', 'flat', 'runs'):
        raise Fault('encode_mode', '制件方式须为定长、行程或自动。')
    rows = b''.join(rowframe.encode(index, row, mode) for index, row in enumerate(image.rows))
    return seal(image, rows)
