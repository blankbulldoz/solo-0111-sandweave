from struct import Struct
from zlib import crc32

from . import flat, runs
from .envelope import CRC
from .faults import Fault
from .limits import MAX_ROW_BYTES

FRAME = Struct('<HBH')
MODES = {'flat': 0, 'runs': 1}


def decode(stream, index, y, width):
    stream.row = y
    start = stream.offset
    ordinal, mode, size = stream.unpack(FRAME)
    if ordinal != index:
        raise Fault('row_sequence', '行编号与预期位置不符。', offset=start, row=y)
    if mode not in (0, 1):
        raise Fault('row_mode', '无法识别的行表达。', offset=start + 2, row=y)
    if not 1 <= size <= MAX_ROW_BYTES:
        raise Fault('row_size', '行负载长度超出范围。', offset=start + 3, row=y)
    at = stream.offset
    payload = stream.take(size)
    digest, = stream.unpack(CRC)
    frame_start = start - stream.base
    if crc32(stream.data[frame_start:stream.position - CRC.size]) != digest:
        raise Fault('row_crc', '单行校验不符。', offset=stream.offset - CRC.size, row=y)
    codec = flat if mode == 0 else runs
    return codec.decode(payload, width, at, y), mode


def encode(index, row, mode):
    if mode == 'flat':
        mode, payload = 0, flat.encode(row)
    elif mode == 'runs':
        mode, payload = 1, runs.encode(row)
    else:
        payload, candidate = flat.encode(row), runs.encode(row)
        mode = 0
        if len(candidate) < len(payload):
            mode, payload = 1, candidate
    frame = FRAME.pack(index, mode, len(payload)) + payload
    return frame + CRC.pack(crc32(frame))
