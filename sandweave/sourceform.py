from .cells import cell_word
from .faults import Fault
from .geometry import Rect
from .model import Map


def rectangle(value):
    if not isinstance(value, dict) or value.keys() != {'x', 'y', 'w', 'h'}:
        raise Fault('rectangle', '矩形需要 x、y、w、h。')
    return Rect(value['x'], value['y'], value['w'], value['h'])


def to_map(source):
    if not isinstance(source, dict) or source.keys() != {'panel', 'revision', 'full', 'rows'}:
        raise Fault('source', '源表需要型面号、修订、整面窗口和读数行。')
    full = rectangle(source['full'])
    rows = source['rows']
    if not isinstance(rows, list) or len(rows) != full.h or any(
            not isinstance(row, list) or len(row) != full.w for row in rows):
        raise Fault('grid_shape', '源表读数行与整面尺寸不一致。')
    words = tuple(tuple(cell_word(cell) for cell in row) for row in rows)
    return Map(source['panel'], source['revision'], full, full, False, words)
