from struct import iter_unpack, pack

from .faults import Fault


def decode(payload, width, offset, row):
    if len(payload) != 2 * width:
        raise Fault('flat_width', '定长行字节数与窗口宽度不符。', offset=offset, row=row)
    return tuple(word for word, in iter_unpack('<h', payload))


def encode(row):
    return pack(f'<{len(row)}h', *row)
