from struct import Struct, iter_unpack

from .cells import MASKED, UNKNOWN
from .cursor import Cursor
from .faults import Fault
from .flat import encode as flat_words

TAG = Struct('<B')
LENGTH = 64


def kind(word):
    if word == UNKNOWN:
        return 0
    if word == MASKED:
        return 1
    return 2


def encode(row):
    data = bytearray()
    i = 0
    while i < len(row):
        group = kind(row[i])
        end = i + 1
        ceiling = min(i + LENGTH, len(row))
        while end < ceiling and kind(row[end]) == group:
            end += 1
        data.append((group << 6) | (end - i - 1))
        if group == 2:
            data.extend(flat_words(row[i:end]))
        i = end
    return bytes(data)


def decode(payload, width, offset, row):
    stream = Cursor(payload, base=offset, row=row)
    cells = []
    while stream.remaining and len(cells) < width:
        at = stream.offset
        tag, = stream.unpack(TAG)
        group, count = tag >> 6, (tag & 63) + 1
        if group == 3:
            raise Fault('run_kind', '无法识别的行程类别。', offset=at, row=row)
        if count > width - len(cells):
            raise Fault('run_width', '行程越过窗口右边界。', offset=at, row=row)
        if group == 2:
            values = [word for word, in iter_unpack('<h', stream.take(2 * count))]
            if MASKED in values or UNKNOWN in values:
                raise Fault('run_depth', '实测行程含有保留的读数值。', offset=at, row=row)
            cells.extend(values)
        else:
            cells.extend([UNKNOWN if group == 0 else MASKED] * count)
    if len(cells) != width:
        raise Fault('run_short', '行程合计短于窗口宽度。', offset=stream.offset, row=row)
    stream.ended()
    return tuple(cells)
